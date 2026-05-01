package com.gb.payment.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.exception.WebhookEventUnmappableException;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Data
@AllArgsConstructor
@NoArgsConstructor
@Builder
@Slf4j
public class WebhookDTO {

    private String event;

    @JsonProperty("event_type")
    private String eventType;

    @JsonProperty("transaction_id")
    private String transactionId;

    // Map webhook event to transaction status
    public TransactionStatus getTransactionStatus() {

        if (this.event == null)
            throw new WebhookEventUnmappableException("null");

        return switch (this.event.toLowerCase()) {
            case "create","agree" -> TransactionStatus.CREATED;
            case "payment_sent" -> TransactionStatus.PENDING_PAY;
            case "payment_received","payment_approved" -> TransactionStatus.PAID;

            case "payment_disbursed", "accept"  -> TransactionStatus.RELEASED;

            case "ship", "receive" -> TransactionStatus.DELIVERED;

            case "refund_resolved", "refund_sent", "reject", "ship_return", "receive_return" -> TransactionStatus.PENDING_REFUND;
            case "payment_refunded", "accept_return" -> TransactionStatus.REFUNDED;

            case "cancel" -> TransactionStatus.CANCELLED;
            case "payment_rejected", "refund_rejected" -> TransactionStatus.FAILED;

            case "complete" -> null; // final state, no status update needed

            default -> {
                log.error("[Webhook DTO] Unmapped Escrow event: " + this.event);
                throw new WebhookEventUnmappableException(event);
            }
        };
    }
}
