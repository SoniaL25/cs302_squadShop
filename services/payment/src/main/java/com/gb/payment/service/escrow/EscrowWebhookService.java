package com.gb.payment.service.escrow;


import com.gb.payment.dto.WebhookDTO;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.service.PaymentService;
import lombok.AllArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@AllArgsConstructor
public class EscrowWebhookService {

    private final EscrowService escrowService;
    private final PaymentService paymentService;

    public void processWebhookEvent(WebhookDTO webhookDTO) {

        // extract data from webhookDTO
        String txnId = webhookDTO.getTransactionId();

        // map to TransactionStatus - may throw WebhookEventUnmappableException
        TransactionStatus status = webhookDTO.getTransactionStatus();

        // fetch from escrow.com -> will throw NullOrEmptyEscrowResponse from escrow if got error
        escrowService.getTransaction(txnId);

        // Now delegate to PaymentService for DB and event handling
        paymentService.handleWebhookResult(txnId, status, webhookDTO.getEvent());
    }
}