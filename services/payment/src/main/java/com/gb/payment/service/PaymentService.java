package com.gb.payment.service;

import com.gb.payment.dto.PaymentEvent;
import com.gb.payment.dto.PaymentLinkDTO;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.exception.EscrowClientException;
import com.gb.payment.exception.EscrowServerException;
import com.gb.payment.exception.PaymentTransactionFailedException;
import com.gb.payment.exception.TransactionNotFoundException;
import com.gb.payment.model.PaymentTransaction;
import com.gb.payment.repo.PaymentTransactionRepository;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import com.gb.payment.service.amqp.PaymentEventPublisher;
import com.gb.payment.service.escrow.EscrowService;
import com.gb.payment.service.grpc.Address;
import com.gb.payment.service.grpc.GroupBuyGrpcClient;

import lombok.extern.slf4j.Slf4j;

import java.util.function.Supplier;
import java.util.*;

@Service
@Slf4j
public class PaymentService {

    private final PaymentTransactionRepository txnRepo;
    private final EscrowService escrowService;
    private final PaymentEventPublisher emailPublisher;
    private final GroupBuyGrpcClient groupbuyClient;

    public PaymentService(PaymentTransactionRepository txnRepo,
            EscrowService escrowService,
            PaymentEventPublisher emailPublisher,
            GroupBuyGrpcClient groupbuyClient) {
        this.txnRepo = txnRepo;
        this.escrowService = escrowService;
        this.emailPublisher = emailPublisher;
        this.groupbuyClient = groupbuyClient;
    }

    private final String CURRENCY = "usd";

    /* =============== FROM GRPC =============== */

    // For Desposit and full payment
    public String getPaymentLink(TransactionType transType, String buyerEmail, String sellerEmail, Long groupBuyId,
            double totalPrice, String itemName, Address addr) {

        // Request for Payment Link
        PaymentLinkDTO paymentLink = escrowService.getPaymentLink(transType, buyerEmail, sellerEmail, groupBuyId,
                totalPrice, itemName, addr, CURRENCY);

        // Create Payment Transaction in database
        createAndSavePaymentTxn(transType, buyerEmail, sellerEmail, groupBuyId, itemName, totalPrice,
                paymentLink.getTransactionId());

        // return payment url
        return paymentLink.getLink();

    }

    // Update Group Buy ID for existing transactions
    public boolean updateGroupBuyId(Long oldGbId, Long newGbId) {
        // Get deposit transaction
        List<PaymentTransaction> txns = txnRepo.findByGroupBuyId(oldGbId);

        if (txns == null) {
            log.error("[Payment Service] Transaction not found for groupBuyId={} for updateGroupBuyId", oldGbId);
            throw new TransactionNotFoundException(oldGbId);
        }

        // Update GroupBuyId
        for (PaymentTransaction txn : txns) {
            updateTransactionGroupBuyId(txn, newGbId);
        }

        return true;

    }

    // For successful delivery - release payments to seller
    public boolean releaseToSeller(Long groupBuyId) {

        log.info("[Payment Service] Releasing payments to sellers for groupBuyId={}", groupBuyId);
        List<PaymentTransaction> transactions = txnRepo.findByGroupBuyIdAndStatus(groupBuyId,
                TransactionStatus.PAID);

        if (transactions == null) {
            log.error("[Payment Service] Transaction not found for groupBuyId={} for releaseToSeller", groupBuyId);
            throw new TransactionNotFoundException(groupBuyId);
        }

        log.info("[Payment Service] Transactions to release for groupBuyId={} : {}", groupBuyId, transactions.size());

        for (PaymentTransaction txn : transactions) {

            String txnId = txn.getEscrowTransactionId();
            String buyerEmail = txn.getBuyerEmail();
            String sellerEmail = txn.getSellerEmail();

            log.info("[Payment Service] Releasing payment txn to seller for groupBuyId={} buyerEmail={}", groupBuyId,
                    buyerEmail);

            boolean released = execute(txn,
                    () -> escrowService.releasePaymentToSeller(txnId, buyerEmail, sellerEmail));

            if (!released) {
                log.error("[Payment Service] Failed to release payment to seller for groupBuyId={} buyerEmail={}",
                        groupBuyId, buyerEmail);
                throw new PaymentTransactionFailedException(groupBuyId, buyerEmail, "release");
            }

            // Update transaction as pending release
            updateTransactionStatus(txn, TransactionStatus.PENDING_RELEASE);

        }

        return true;
    }

    // For failed delivery - refund all buyers
    public boolean refundToBuyers(TransactionType txnType, Long groupBuyId, List<String> buyerEmails) {

        // Release payment to seller for every transaction
        for (String buyerEmail : buyerEmails) {

            // Get deposit transaction
            PaymentTransaction txn = txnRepo.findByGroupBuyIdAndBuyerEmailAndTransactionType(groupBuyId, buyerEmail,
                    txnType);
            log.info("[Payment Service] Refunding to buyer for groupBuyId={} buyerEmail={}, txnType={}", groupBuyId,
                    buyerEmail, txnType);

            if (txn == null) {
                log.error("[Payment Service] Transaction not found for groupBuyId={} buyerEmail={} for refundToBuyers",
                        groupBuyId, buyerEmail);
                throw new TransactionNotFoundException(groupBuyId, buyerEmail);
            }

            // Get transaction details
            String txnId = txn.getEscrowTransactionId();
            String sellerEmail = txn.getSellerEmail();

            // Request for refund
            boolean refunded = execute(txn,
                    () -> escrowService.refundTransaction(txnId, buyerEmail, sellerEmail));

            if (!refunded) {
                log.error("[Payment Service] Refund failed for groupBuyId={} buyerEmail={}", groupBuyId, buyerEmail);
                throw new PaymentTransactionFailedException(groupBuyId, buyerEmail, "refund");
            }

            // Update transaction as pending refund
            updateTransactionStatus(txn, TransactionStatus.PENDING_REFUND);
        }

        return true;
    }

    // =============== FROM WEBHOOK ===============

    public void handleWebhookResult(String txnId, TransactionStatus newStatus, String escrowEvent) {

        // Get transaction from db
        PaymentTransaction txn = txnRepo.findByEscrowTransactionId(txnId);
        if (txn == null) {
            log.error("[Payment Service] Transaction not found for escrow txnId={} in webhook handling", txnId);
            throw new TransactionNotFoundException(txnId);
        }

        // Extract transaction info
        Long gbId = txn.getGroupBuyId();
        String buyerEmail = txn.getBuyerEmail();
        TransactionType type = txn.getTransactionType();
        TransactionStatus currStatus = txn.getStatus();

        log.info("[Payment Service] Webhook for escrow id: {}", txnId);
        log.info("[Payment Service] Webhook for {} of {} returned {} transaction: {}", type, buyerEmail, newStatus,
                txn.toString());
        log.info("[Payment Service] New status: {}, Current status: {}", newStatus, currStatus);
        // if status unchanged, do nothing
        if (Objects.equals(newStatus, currStatus)) {
            log.debug("[Payment Service] No status change for txnId={}, currentStatus={}", txnId, currStatus);
        } else {
            // Always update DB and publish event first
            saveInDbAndPublishEvent(txn, newStatus);
        }
        
        // Dispatch notification based on new status
        boolean grpcSuccess = false;
        if ("payment_sent".equals(escrowEvent)) {
            // publishPaymentEvent(txn, newStatus);
            grpcSuccess = notifyGrpcAbtBuyer(buyerEmail, gbId, type, newStatus);
        } else if ("accept".equals(escrowEvent)) {
            grpcSuccess = notifyGrpcAbtGroupIfAll(gbId, buyerEmail, type, newStatus);
        } else if ("accept_return".equals(escrowEvent)) {
            if (type == TransactionType.DEPOSIT) {
                grpcSuccess = notifyGrpcAbtBuyer(buyerEmail, gbId, type, newStatus);
            } else {
                grpcSuccess = notifyGrpcAbtGroupIfAll(gbId, buyerEmail, type, newStatus);
            }
        } else if ("payment_rejected".equals(escrowEvent) || "refund_rejected".equals(escrowEvent)) {
            grpcSuccess = notifyGrpcAbtBuyer(buyerEmail, gbId, type, newStatus);
        } else {
            log.warn("[Payment Service] Unknown transaction status {}", newStatus);
        }

        log.info("[Payment] GPRC response: {}", grpcSuccess);
    }

    // =============== DATABASE HELPER METHODS ===============

    // Create and save new payment transaction
    @Transactional
    private void createAndSavePaymentTxn(TransactionType transType, String buyerEmail, String sellerEmail,
            Long groupBuyId,
            String itemName,
            double deposit_amt, String txnId) {

        // create txn
        PaymentTransaction tx = new PaymentTransaction(
                groupBuyId,
                txnId,
                transType,
                CURRENCY,
                itemName,
                buyerEmail,
                sellerEmail,
                deposit_amt,
                TransactionStatus.CREATED);

        // save txn
        txnRepo.save(tx);
        log.info("[Payment Service] Created new payment transaction with escrowId: {} for buyer: {}", txnId, buyerEmail);
    }

    // Update transaction status
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    private PaymentTransaction updateTransactionStatus(PaymentTransaction txn, TransactionStatus status) {
        log.info("[Payment Service] Updating transaction status to {} for txnId={}", status,
                txn.getEscrowTransactionId());
        txn.setStatus(status);
        return txnRepo.save(txn);
    }

    // Update transaction group buy ID
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    private void updateTransactionGroupBuyId(PaymentTransaction txn, Long newGbId) {
        txn.setGroupBuyId(newGbId);
        txnRepo.save(txn);
    }

    // =============== PROCESS HELPER METHODS ===============

    // Execute escrow action with error handling
    private <T> T execute(PaymentTransaction txn, Supplier<T> action) {
        Long groupBuyId = txn.getGroupBuyId();
        String buyerEmail = txn.getBuyerEmail();

        try {
            return action.get();
        } catch (EscrowServerException | EscrowClientException e) {
            log.error("[Payment Service] Escrow error for groupBuyId={} buyerEmail={}: {}", groupBuyId, buyerEmail,
                    e.getMessage());
            updateTransactionStatus(txn, TransactionStatus.FAILED);
            throw e;
        } catch (Exception e) {
            log.error("[Payment Service] System error for groupBuyId={} buyerEmail={}", groupBuyId, buyerEmail, e);
            updateTransactionStatus(txn, TransactionStatus.FAILED);
            throw e;
        }
    }

    // Save transaction in DB and publish event
    private void saveInDbAndPublishEvent(PaymentTransaction txn, TransactionStatus status) {
        PaymentTransaction updatedTxn = updateTransactionStatus(txn, status);
        publishPaymentEvent(updatedTxn, status);
    }

    // =============== COMMUNICATION METHODS ===============

    // Publish payment event to email service
    private void publishPaymentEvent(PaymentTransaction txn, TransactionStatus status) {
        PaymentEvent event = createPaymentEvent(txn);
        log.info("[Payment Service] Publishing payment event: {} of txn: {}", event.toString(), txn.toString());

        switch (status) {
            case PENDING_PAY -> {
                if (txn.getTransactionType() == TransactionType.DEPOSIT) {
                    emailPublisher.publishDepositHeld(event);
                }
            }
            case REFUNDED -> {
                if (txn.getTransactionType() == TransactionType.DEPOSIT) {
                    emailPublisher.publishLeaveGroup(event);
                } else {
                    emailPublisher.publishDeliveryFail(event);
                }
            }
            case RELEASED -> emailPublisher.publishDeliverySuccess(event);
            case FAILED -> emailPublisher.publishTransactionFail(event);
            default -> log.warn("[Payment Service] AMQP: Invalid transaction status: {}", status);
        }
    }

    // Create payment event from transaction
    private PaymentEvent createPaymentEvent(PaymentTransaction txn) {

        PaymentEvent event = new PaymentEvent();
        event.setOrderId(txn.getEscrowTransactionId());
        event.setBuyerEmail(txn.getBuyerEmail());
        event.setProductName(txn.getItemName());

        if (txn.getStatus() == TransactionStatus.REFUNDED) {
            event.setRefundAmount(txn.getAmount());
        } else {
            event.setAmount(txn.getAmount());
        }

        return event;
    }

    // notify a specific buyer via gRPC and log result
    private boolean notifyGrpcAbtBuyer(String buyerEmail, Long gbId, TransactionType type, TransactionStatus status) {
        log.info("[Payment Service] notify GRPC about buyer: {} status: {}", buyerEmail, status);
        boolean response = groupbuyClient.sendPaymentCallback(buyerEmail, gbId, formGRPCPaymentStatus(type, status));
        log.info("[Payment Service] gRPC {} callback success={} for groupBuyId={} (type={}, buyer={})", status, response, gbId, type, buyerEmail);
        return response;
    }

    // notify group (empty buyerEmail) only when all txns for the group are in the given status
    private boolean notifyGrpcAbtGroupIfAll(Long gbId, String buyerEmail, TransactionType type, TransactionStatus status) {
        log.info("[Payment Service] notify GRPC about buyers ALL: {} status: {}", buyerEmail, status);
        boolean response = false;
        if (areAllTransactionsInStatus(gbId, status)) {
            response = groupbuyClient.sendPaymentCallback("", gbId, formGRPCPaymentStatus(type, status));
            log.info("[Payment Service] gRPC {} callback success={}type={}, buyer={})", status, response, type, buyerEmail);
        } else {
            log.debug("[Payment Service] Not all transactions reached {} for groupBuyId={}", status, gbId);
        }

        return response;
    }

    // =============== FILTER & FORMAT HELPER METHODS ===============

    // Check if all transactions for a group buy are in the given status
    private boolean areAllTransactionsInStatus(Long groupId, TransactionStatus status) {
        List<PaymentTransaction> txns = txnRepo.findByGroupBuyId(groupId);
        return !txns.isEmpty() && txns.stream()
                .allMatch(t -> t.getStatus() == status);
    }

    // Format gRPC payment status string
    private String formGRPCPaymentStatus(TransactionType type, TransactionStatus status) {
        String grpcStatusStr = type.toString().toUpperCase() + "_" + status.toString().toUpperCase();
        log.info("[Payment Service] grpc payment status: {}", grpcStatusStr);
        return grpcStatusStr;
    }

}
