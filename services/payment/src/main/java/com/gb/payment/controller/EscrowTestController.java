package com.gb.payment.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.gb.payment.dto.PaymentLinkDTO;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.escrow.EscrowService;
import com.gb.payment.service.grpc.Address;

import lombok.RequiredArgsConstructor;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

/**
 * FOR TESTING: Simple REST controller for testing EscrowService functionality.
 */
@RestController
@RequestMapping("/api/escrow")
@RequiredArgsConstructor
public class EscrowTestController {

    private final EscrowService escrowService;

    /**
     * Create a payment link (simulate checkout)
     */
    @PostMapping(value = "/payment-link", produces = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<PaymentLinkDTO> createPaymentLink(@RequestBody PaymentLinkRequestTest req) {

        Address addr = Address.newBuilder()
                .setLine1("bk001 abc street")
                .setCity("Singapore")
                .setState("Central")
                .setCountry("SG")
                .setPostCode("123456")
                .build();

        PaymentLinkDTO link = escrowService.getPaymentLink(
                TransactionType.valueOf(req.transType()), req.buyerEmail(), req.sellerEmail(),
                req.groupBuyId(), req.totalPrice(),
                req.itemTitle(), addr, "usd");

        return ResponseEntity.ok(link);
    }

    /**
     * Refund full transaction
     */
    @PostMapping("/refund")
    public ResponseEntity<Boolean> refundTransaction(
            @RequestParam String txnId,
            @RequestParam String buyerEmail,
            @RequestParam String sellerEmail) {
        boolean success = escrowService.refundTransaction(txnId, buyerEmail, sellerEmail);
        return ResponseEntity.ok(success);
    }

    /**
     * Release payment to seller
     */
    @PostMapping("/release")
    public ResponseEntity<Boolean> releasePayment(
            @RequestParam String txnId,
            @RequestParam String buyerEmail,
            @RequestParam String sellerEmail) {
        boolean success = escrowService.releasePaymentToSeller(txnId, buyerEmail, sellerEmail);
        return ResponseEntity.ok(success);
    }

    /**
     * Get escrow transaction details
     */
    @GetMapping("/transaction/{txnId}")
    public ResponseEntity<JsonNode> getTransaction(@PathVariable String txnId) {
        JsonNode txn = escrowService.getTransaction(txnId);
        return ResponseEntity.ok(txn);
    }

    /**
     * Approval of payment in by integrator helper
     */
    @GetMapping("/transaction/{txnId}/{amt}")
    public ResponseEntity<JsonNode> approvePayment(@PathVariable String txnId) {
        JsonNode txn = escrowService.approvalPayment(txnId, 0, "bunnyje03@gmail.com");
        return ResponseEntity.ok(txn);
    }

    // --- Request and Response DTOs for testing ---
    public record PaymentLinkRequestTest(
        String buyerEmail,
        String sellerEmail,
        long groupBuyId,
        double totalPrice,
        String itemTitle,
        String transType) {
    }
}