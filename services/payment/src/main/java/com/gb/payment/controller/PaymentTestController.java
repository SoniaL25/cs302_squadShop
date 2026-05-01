package com.gb.payment.controller;

import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.PaymentService;
import com.gb.payment.service.grpc.Address;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.extern.slf4j.Slf4j;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

import java.util.List;

@RestController
@RequestMapping("/api/payments")
@Slf4j
@AllArgsConstructor
public class PaymentTestController {

    private final PaymentService paymentService;

    /**
     * Generate payment link for deposit or full payment
     * POST /api/payments/link
     */
    @PostMapping("/link")
    public ResponseEntity<PaymentLinkResponse> getPaymentLink(
            @Valid @RequestBody PaymentLinkRequest request) {
        
        log.info("Received payment link request for buyer={}, groupBuyId={}, type={}", 
                request.getBuyerEmail(), request.getGroupBuyId(), request.getTransactionType());

        Address addr = Address.newBuilder()
                .setLine1("bk001 abc street")
                .setCity("Singapore")
                .setState("Central")
                .setCountry("SG")
                .setPostCode("123456")
                .build();

        String paymentUrl = paymentService.getPaymentLink(
                request.getTransactionType(),
                request.getBuyerEmail(),
                request.getSellerEmail(),
                request.getGroupBuyId(),
                request.getTotalPrice(),
                request.getItemName(),
                addr
        );

        PaymentLinkResponse response = new PaymentLinkResponse(paymentUrl);
        return ResponseEntity.ok(response);
    }

    /**
     * Update group buy ID for existing transactions
     * PUT /api/payments/groupbuy/{oldGroupBuyId}
     */
    @PutMapping("/groupbuy/{oldGroupBuyId}")
    public ResponseEntity<UpdateGroupBuyIdResponse> updateGroupBuyId(
            @PathVariable Long oldGroupBuyId,
            @Valid @RequestBody UpdateGroupBuyIdRequest request) {
        
        log.info("Updating groupBuyId from {} to {}", oldGroupBuyId, request.getNewGroupBuyId());

        boolean success = paymentService.updateGroupBuyId(oldGroupBuyId, request.getNewGroupBuyId());
        
        UpdateGroupBuyIdResponse response = new UpdateGroupBuyIdResponse(success, 
                "Group buy ID updated successfully");
        return ResponseEntity.ok(response);
    }

    /**
     * Release payments to seller for successful delivery
     * POST /api/payments/release/{groupBuyId}
     */
    @PostMapping("/release/{groupBuyId}")
    public ResponseEntity<ReleasePaymentResponse> releaseToSeller(@PathVariable Long groupBuyId) {
        
        log.info("Releasing payments to seller for groupBuyId={}", groupBuyId);

        paymentService.releaseToSeller(groupBuyId);

        log.info("Payments released to seller for groupBuyId={}", groupBuyId);
        
        ReleasePaymentResponse response = new ReleasePaymentResponse(true, 
                "Payment release initiated successfully");  
        return ResponseEntity.ok(response);
    }

    /**
     * Refund payments to buyers for failed delivery
     * POST /api/payments/refund/{groupBuyId}
     */
    @PostMapping("/refund/{groupBuyId}")
    public ResponseEntity<RefundPaymentResponse> refundToBuyers(
            @PathVariable Long groupBuyId,
            @Valid @RequestBody RefundRequest request) {
        
        log.info("Processing refunds for groupBuyId={}, buyers count={}", 
                groupBuyId, request.getBuyerEmails().size());

        boolean success = paymentService.refundToBuyers(request.getTransactionType(), groupBuyId, request.getBuyerEmails());
        
        RefundPaymentResponse response = new RefundPaymentResponse(success, 
                "Refund initiated successfully");
        return ResponseEntity.ok(response);
    }

    /**
     * Webhook endpoint to handle payment status updates from escrow service
     * POST /api/payments/webhook
     */
    @PostMapping("/webhook")
    public ResponseEntity<WebhookResponse> handleWebhook(
            @Valid @RequestBody WebhookRequest request) {
        
        log.info("Received webhook for transactionId={}, status={}", 
                request.getTransactionId(), request.getStatus());

        paymentService.handleWebhookResult(request.getTransactionId(), request.getStatus(), request.getEvent());
        
        WebhookResponse response = new WebhookResponse(true, "Webhook processed successfully");
        return ResponseEntity.ok(response);
    }

    // =============== REQUEST DTOs ===============

    @Data
    public static class PaymentLinkRequest {
        @NotNull(message = "Transaction type is required")
        private TransactionType transactionType;

        @NotNull(message = "Buyer email is required")
        @Email(message = "Invalid buyer email format")
        private String buyerEmail;

        @NotNull(message = "Seller email is required")
        @Email(message = "Invalid seller email format")
        private String sellerEmail;

        @NotNull(message = "Group buy ID is required")
        @Positive(message = "Group buy ID must be positive")
        private Long groupBuyId;

        @NotNull(message = "Total price is required")
        @Positive(message = "Total price must be positive")
        private Double totalPrice;

        @NotNull(message = "Item name is required")
        private String itemName;

    }

    @Data
    public static class UpdateGroupBuyIdRequest {
        @NotNull(message = "New group buy ID is required")
        @Positive(message = "New group buy ID must be positive")
        private Long newGroupBuyId;
    }

    @Data
    public static class RefundRequest {
        @NotNull(message = "Buyer emails list is required")
        private List<@Email(message = "Invalid email format") String> buyerEmails;
        @NotNull(message = "Transaction type is required")
        private TransactionType transactionType;
    }

    @Data
    public static class WebhookRequest {
        @NotNull(message = "Transaction ID is required")
        private String transactionId;

        @NotNull(message = "Transaction status is required")
        private TransactionStatus status;

        @NotNull(message = "Escrow event is required")
        private String event;
    }

    // =============== RESPONSE DTOs ===============

    @Data
    @AllArgsConstructor
    public static class PaymentLinkResponse {
        private String paymentUrl;
    }

    @Data
    @AllArgsConstructor
    public static class UpdateGroupBuyIdResponse {
        private boolean success;
        private String message;
    }

    @Data
    @AllArgsConstructor
    public static class ReleasePaymentResponse {
        private boolean success;
        private String message;
    }

    @Data
    @AllArgsConstructor
    public static class RefundPaymentResponse {
        private boolean success;
        private String message;
    }

    @Data
    @AllArgsConstructor
    public static class WebhookResponse {
        private boolean success;
        private String message;
    }
}