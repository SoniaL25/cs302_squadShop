package com.gb.payment.service.escrow;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.gb.payment.dto.WebhookDTO;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.service.PaymentService;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class EscrowWebhookServiceTest {

    @Mock
    private EscrowService escrowService;
    @Mock
    private PaymentService paymentService;

    @InjectMocks
    private EscrowWebhookService webhookService;

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Test
    void processWebhookEvent_ShouldProcessSuccessfully() {
        WebhookDTO webhookDTO = WebhookDTO.builder()
                .event("payment_received")
                .eventType("transaction.payment_received")
                .transactionId("txn123")
                .build();

        JsonNode mockTransaction = objectMapper.createObjectNode();
        when(escrowService.getTransaction("txn123")).thenReturn(mockTransaction);

        doNothing()
            .when(paymentService)
            .handleWebhookResult(
                anyString(),
                any(TransactionStatus.class),
                eq(webhookDTO.getEvent())
            );

        webhookService.processWebhookEvent(webhookDTO);

        verify(escrowService).getTransaction("txn123");

        verify(paymentService)
            .handleWebhookResult(
                eq("txn123"),
                eq(TransactionStatus.PAID),
                eq(webhookDTO.getEvent())
            );
    }
}