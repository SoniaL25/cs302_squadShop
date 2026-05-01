package com.gb.payment.service;

import com.gb.payment.dto.PaymentLinkDTO;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.model.PaymentTransaction;
import com.gb.payment.repo.PaymentTransactionRepository;
import com.gb.payment.service.amqp.PaymentEventPublisher;
import com.gb.payment.service.escrow.EscrowService;
import com.gb.payment.service.grpc.Address;
import com.gb.payment.service.grpc.GroupBuyGrpcClient;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import java.util.Arrays;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class PaymentServiceTest {

    @Mock
    private PaymentTransactionRepository txnRepo;
    @Mock
    private EscrowService escrowService;
    @Mock
    private PaymentEventPublisher emailPublisher;
    @Mock
    private GroupBuyGrpcClient groupbuyClient;

    @InjectMocks
    private PaymentService paymentService;

    @Test
    void getPaymentLink_ShouldReturnPaymentUrl() {
        PaymentLinkDTO mockLink = new PaymentLinkDTO("http://payment.url", "txn123");
        when(escrowService.getPaymentLink(any(), anyString(), anyString(), anyLong(), anyDouble(), anyString(), any(), anyString()))
                .thenReturn(mockLink);

        Address address = Address.newBuilder().setLine1("test").setCity("test").setState("test").setCountry("SG").setPostCode("123456").build();
        String result = paymentService.getPaymentLink(TransactionType.DEPOSIT, "buyer@test.com", "seller@test.com", 1L, 100.0, "Test Item", address);

        assertEquals("http://payment.url", result);
        verify(txnRepo).save(any(PaymentTransaction.class));
    }

    @Test
    void updateGroupBuyId_ShouldUpdateTransactions() {
        PaymentTransaction txn = new PaymentTransaction();
        txn.setGroupBuyId(1L);
        when(txnRepo.findByGroupBuyId(1L)).thenReturn(Arrays.asList(txn));
        when(txnRepo.save(any(PaymentTransaction.class))).thenReturn(txn);

        boolean result = paymentService.updateGroupBuyId(1L, 2L);

        assertTrue(result);
        verify(txnRepo).save(txn);
        assertEquals(2L, txn.getGroupBuyId());
    }

    @Test
    void releaseToSeller_ShouldReleasePayments() {
        PaymentTransaction txn = new PaymentTransaction();
        txn.setEscrowTransactionId("txn123");
        txn.setBuyerEmail("buyer@test.com");
        txn.setSellerEmail("seller@test.com");
        txn.setStatus(TransactionStatus.PAID);
        when(txnRepo.findByGroupBuyIdAndStatus(1L, TransactionStatus.PAID)).thenReturn(Arrays.asList(txn));
        when(txnRepo.save(any(PaymentTransaction.class))).thenReturn(txn);
        when(escrowService.releasePaymentToSeller(anyString(), anyString(), anyString())).thenReturn(true);

        boolean result = paymentService.releaseToSeller(1L);

        assertTrue(result);
        verify(escrowService).releasePaymentToSeller("txn123", "buyer@test.com", "seller@test.com");
    }

    @Test
    void refundToBuyers_ShouldRefundPayments() {
        PaymentTransaction txn = new PaymentTransaction();
        txn.setEscrowTransactionId("txn123");
        txn.setSellerEmail("seller@test.com");
        txn.setStatus(TransactionStatus.PAID);
        when(txnRepo.findByGroupBuyIdAndBuyerEmailAndTransactionType(1L, "buyer@test.com", TransactionType.DEPOSIT)).thenReturn(txn);
        when(txnRepo.save(any(PaymentTransaction.class))).thenReturn(txn);
        when(escrowService.refundTransaction(anyString(), anyString(), anyString())).thenReturn(true);

        boolean result = paymentService.refundToBuyers(TransactionType.DEPOSIT, 1L, Arrays.asList("buyer@test.com"));

        assertTrue(result);
        verify(escrowService).refundTransaction("txn123", "buyer@test.com", "seller@test.com");
    }

    @Test
    void handleWebhookResult_ShouldProcessWebhook() {
        PaymentTransaction txn = new PaymentTransaction();
        txn.setEscrowTransactionId("txn123");
        txn.setGroupBuyId(1L);
        txn.setBuyerEmail("buyer@test.com");
        txn.setTransactionType(TransactionType.DEPOSIT);
        txn.setStatus(TransactionStatus.CREATED);
        when(txnRepo.findByEscrowTransactionId("txn123")).thenReturn(txn);
        when(txnRepo.save(any(PaymentTransaction.class))).thenReturn(txn);
        when(groupbuyClient.sendPaymentCallback(anyString(), anyLong(), anyString())).thenReturn(true);

        paymentService.handleWebhookResult("txn123", TransactionStatus.PENDING_PAY, "payment_sent");

        verify(txnRepo).save(txn);
        verify(emailPublisher).publishDepositHeld(any());
        verify(groupbuyClient).sendPaymentCallback("buyer@test.com", 1L, "DEPOSIT_PENDING_PAY");
    }
}