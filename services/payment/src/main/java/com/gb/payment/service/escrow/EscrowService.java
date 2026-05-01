package com.gb.payment.service.escrow;

import com.fasterxml.jackson.databind.JsonNode;
import com.gb.payment.dto.PaymentLinkDTO;
import com.gb.payment.dto.PaymentRequestDTO;
import com.gb.payment.enums.EscrowAction;
import com.gb.payment.exception.MissingSellerDisbursementMethodException;
import com.gb.payment.exception.NullOrEmptyEscrowResponse;
import com.gb.payment.exception.PaymentMethodNotFoundException;
import com.gb.payment.service.grpc.Address;

import lombok.AllArgsConstructor;
import lombok.extern.slf4j.Slf4j;

import com.gb.payment.enums.TransactionType;

import java.util.List;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Function;
import java.util.stream.StreamSupport;

import reactor.core.publisher.Mono;

import org.springframework.stereotype.Service;

@Service
@Slf4j
@AllArgsConstructor
public class EscrowService {

    private final EscrowClient escrow;
    private final EscrowRequestBuilder builder;

    private record RefundStep(String txnId, String customEmail, EscrowAction action, String statusKey) {
        public RefundStep(String txnId, String customEmail, EscrowAction action) {
            this(txnId, customEmail, action, EscrowAction.getPastTense(action));
        }
    }

    // Get Payment Link
    public PaymentLinkDTO getPaymentLink(TransactionType transType, String buyerEmail, String sellerEmail,
            Long groupBuyId,
            double totalPrice, String itemName, Address addr, String currency) {

        // build payment request
        PaymentRequestDTO request = builder.buildPaymentRequestDTO(
                transType, groupBuyId, buyerEmail, sellerEmail, currency, itemName, totalPrice, addr );

        log.info("[Escrow Service] Payment Request DTO: {}", request);

        // call escrow api
        JsonNode response = handleBlocking(escrow.getEscrowPayLink(request), node -> node);

        // build payment link
        String link = response.has("landing_page") ? response.get("landing_page").asText() : "";
        String txnId = response.has("transaction_id") ? response.get("transaction_id").asText() : "";

        return new PaymentLinkDTO(link, txnId);
    }

    // Refund full payment
    public boolean refundTransaction(String txnId, String buyerEmail, String sellerEmail) {
        AtomicReference<String> justFinish = new AtomicReference<>("");
        try {
            List<RefundStep> steps = List.of(
                    new RefundStep(txnId, sellerEmail, EscrowAction.SHIP),
                    new RefundStep(txnId, buyerEmail, EscrowAction.RECEIVE),
                    new RefundStep(txnId, buyerEmail, EscrowAction.REJECT),
                    new RefundStep(txnId, buyerEmail, EscrowAction.SHIP_RETURN),
                    new RefundStep(txnId, sellerEmail, EscrowAction.RECEIVE_RETURN),
                    new RefundStep(txnId, sellerEmail, EscrowAction.ACCEPT_RETURN));

            boolean allOk = runSteps(steps, justFinish::set);
            if (!allOk) {
                log.error("[Escrow Service] Refund process failed for txnId={}, lastStep={}", txnId, justFinish.get());
            }
            return allOk;

        } catch (Exception e) {
            log.error("[Escrow Service] Error during refund process for txnId={}: {}, lastStep={}", txnId,
                    e.getMessage(), justFinish.get());
            return false;
        }
    }

    // Release payment to Seller
    public boolean releasePaymentToSeller(String txnId, String buyerEmail, String sellerEmail) {

        List<RefundStep> steps = List.of(
                new RefundStep(txnId, sellerEmail, EscrowAction.SHIP, "shipped")); // ensure shipped first

        // perform ship
        if (!runSteps(steps, s -> {
        })) {
            log.error("[Escrow Service] Cannot release payment as item not yet marked shipped for txnId {}", txnId);
            return false;
        }

        // Ensure seller disbursement method is set
        boolean sellerDisbursementMethodSet = setSellerDisbursementMethod(txnId, sellerEmail);
        if (!sellerDisbursementMethodSet) {
            log.error("[Escrow Service] Cannot release payment as seller disbursement method not set for txnId {}",
                    txnId);
            return false;
        }

        // Buyer receive & accept
        List<RefundStep> finalSteps = List.of(
                new RefundStep(txnId, buyerEmail, EscrowAction.RECEIVE),
                new RefundStep(txnId, buyerEmail, EscrowAction.ACCEPT));

        boolean finalOk = runSteps(finalSteps, s -> {
        });
        if (!finalOk) {
            log.error("[Escrow Service] Cannot release payment as final buyer steps not completed for txnId {}", txnId);
        }
        return finalOk;
    }

    // Get Transaction from Escrow.com
    public JsonNode getTransaction(String txnId) {
        return handleBlocking(escrow.getTransaction(txnId), node -> node);
    }

    // Get Transaction from Escrow.com
    public JsonNode approvalPayment(String txnId, double amt, String sellerEmail) {

        // Ensure seller disbursement method is set
        boolean sellerDisbursementMethodSet = setSellerDisbursementMethod(txnId, sellerEmail);
        if (!sellerDisbursementMethodSet) {
            log.error("[Escrow Service] Escrow cannot receive payment as seller disbursement method not set for txnId {}", txnId);
            throw new MissingSellerDisbursementMethodException(txnId, sellerEmail);
        }

        return handleBlocking(escrow.approvePayment(txnId, amt), node -> node);
    }

    /* ============ HELPER METHODS ============ */

    // Run refund or release steps
    private boolean runSteps(List<RefundStep> steps, java.util.function.Consumer<String> lastStepUpdater) {
        String lastFinished = "";
        for (RefundStep step : steps) {
            String statusKey = step.statusKey();
            log.info("[Escrow Service] Performing step: txnId={}, action={}, statusKey={}", step.txnId(),
                    step.action(), statusKey);

            boolean success = performEscrowAction(step.txnId(), step.customEmail(), step.action(), statusKey);
            if (!success) {
                lastStepUpdater.accept(lastFinished);
                return false;
            }

            lastFinished = statusKey;
            log.info("[Escrow Service] Successfully performed step: action={}, statusKey={}", step.action(), statusKey);
            lastStepUpdater.accept(lastFinished);
        }
        return true;
    }

    // Perform individual escrow action with error handling
    private boolean performEscrowAction(String txnId, String custEmail, EscrowAction action, String statusKey) {
        try {
            boolean result = handleBlocking(
                    escrow.setTransactionStatus(txnId, custEmail, action),
                    node -> {
                        JsonNode items = node.path("items");

                        // After rejected, items may be empty
                        if (items.isMissingNode() || !items.isArray() || items.isEmpty()) {
                            log.error("[Escrow Service] No items found in Escrow response for statusKey '{}'",
                                    statusKey);
                            // If no items, true for only "returned" statuses (same behaviour as before)
                            return statusKey != null && (statusKey.endsWith("_returned") || statusKey.equals("rejected"));
                        }

                        // Return true if any item has this status true (previous logic returned true on
                        // first match)
                        return StreamSupport.stream(items.spliterator(), false)
                                .anyMatch(item -> item.path("status").path(statusKey).asBoolean(false));
                    });

            log.info("[Escrow Service] Escrow action result for statusKey '{}': {}", statusKey, result);
            return result;

        } catch (Exception e) {
            // get error message
            String body = e.getMessage();

            // Handle expected "already done" errors gracefully
            log.error("[Escrow Service] Unexpected error performing action for statusKey '{}': {}", statusKey, body);
            if (body != null && (body.contains("already") || body.contains("at this point in the transaction")
                    || body.contains("at this stage in the transaction"))) {
                log.info("[Escrow Service] Skipping step for statusKey '{}' because item already in desired state",
                        statusKey);
                return true; // treat as success
            }

            return false; // treat as failure
        }
    }

    // Blocking handler for Mono<JsonNode> responses
    private <T> T handleBlocking(Mono<JsonNode> responseMono, Function<JsonNode, T> mapper) {
        JsonNode node = responseMono.block();
        log.info("[Escrow Service] Response from Escrow: {}", node);
        if (node == null) {
            log.error("[Escrow Service] Escrow response is null");
            throw new NullOrEmptyEscrowResponse();
        }
        return mapper.apply(node);
    }

    // Extract wire payment method ID from seller disbursement methods
    private String extractWirePaymentId(JsonNode rootNode) {
        if (rootNode == null || !rootNode.has("saved_disbursement_methods")) {
            return null;
        }

        // Find wire transfer method
        for (JsonNode methodNode : rootNode.get("saved_disbursement_methods")) {
            String type = methodNode.path("type").asText(null);
            if ("wire_transfer".equals(type) && methodNode.has("id")) {
                return methodNode.get("id").asText();
            }
        }

        return null; // no matching wire payment found
    }

    // Ensure seller disbursement method is set to wire payment
    private boolean setSellerDisbursementMethod(String txnId, String sellerEmail) {

        // Extract transaction from escrow.com
        JsonNode root = handleBlocking(escrow.getTransaction(txnId), node -> node);
        boolean disbursementSelected = isDisbursementMethodSet(root);

        // If not selected, set it to wire payment
        if (!disbursementSelected) {
            // Get the seller disbursement methods (Mono<JsonNode>) & Extract wire payment
            // ID using handleBlocking + getWirePaymentId
            String wirePaymentId = handleBlocking(escrow.getSellerDisbusementMethods(txnId, sellerEmail),
                    this::extractWirePaymentId);
            // if no wire payment method found, throw exception
            if (wirePaymentId == null) {
                log.error("[Escrow Service] No wire payment method found for seller {}", sellerEmail);
                throw new PaymentMethodNotFoundException(sellerEmail, wirePaymentId);
            }
            // Set seller disbursement method to wire payment
            JsonNode response = handleBlocking(escrow.setSellerDisbusementMethods(txnId, sellerEmail, wirePaymentId),
                    node -> node);

            log.info("[Escrow Service] response after setting disbusement method: {}", response);
            if (!isDisbursementMethodSetProperly(response, wirePaymentId)) {
                log.error("[Escrow Service] Failed to set disbursement method for seller {}", sellerEmail);
                return false;
            }
        }

        return true; // already set
    }

    // Check if disbursement method is already set
    private boolean isDisbursementMethodSet(JsonNode root) {

        // Check if disbursement method already selected
        return StreamSupport.stream(root.path("parties").spliterator(), false)
                .filter(p -> "seller".equals(p.path("role").asText()))
                .map(p -> p.path("disbursement_method_selected").asBoolean(false))
                .findFirst()
                .orElse(false);
    }

    private boolean isDisbursementMethodSetProperly(JsonNode root, String dmId) {
        // Check if disbursement method already selected
        return root.path("selected_disbursement_method") != null && root.path("selected_disbursement_method").path("id").asText().equals(dmId);
    }

}