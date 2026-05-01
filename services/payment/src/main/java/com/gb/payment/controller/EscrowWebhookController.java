package com.gb.payment.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.gb.payment.service.escrow.EscrowWebhookService;

import lombok.extern.slf4j.Slf4j;

import com.gb.payment.dto.WebhookDTO;
import com.gb.payment.exception.WebhookEventUnmappableException;
import com.gb.payment.exception.NullOrEmptyEscrowResponse;
import com.gb.payment.exception.TransactionNotFoundException;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.MediaType;

@RestController
@Slf4j
@RequestMapping("/webhook/escrow")
public class EscrowWebhookController {

    @Value("${app.environment:unknown}")
    private String appEnvironment;

    @Value("${tunnel.url:unknown}")
    private String tunnelUrl;

    private final EscrowWebhookService webhookHandler;

    public EscrowWebhookController(EscrowWebhookService webhookHandler) {
        this.webhookHandler = webhookHandler;
    }

    @GetMapping
    public ResponseEntity<String> showEnv() {
        String html = "<p>Environment: " + appEnvironment + "<br>Webhook base: " + tunnelUrl + "</p>";
        return ResponseEntity.ok().contentType(MediaType.TEXT_HTML).body(html);
    }

    

    @PostMapping
    public ResponseEntity<String> receiveWebhook(@RequestBody(required = false) JsonNode payload) {
        try {
            // Validate payload exists
            if (payload == null || payload.isEmpty()) {
                log.warn("[EscrowWebhook] Empty payload from Escrow");
                return ResponseEntity.ok("Ignored: empty payload");
            }

            // Extract and validate required fields
            String event = payload.path("event").asText(null);
            String eventType = payload.path("event_type").asText(null);
            String txnId = payload.path("transaction_id").asText(null);

            if (isBlank(event) || isBlank(eventType) || isBlank(txnId)) {
                log.warn("[EscrowWebhook] Missing required field(s): {}", payload);
                return ResponseEntity.ok("Ignored: missing fields");
            }

            // Process webhook
            WebhookDTO webhookDTO = WebhookDTO.builder()
                    .event(event.toLowerCase())
                    .eventType(eventType)
                    .transactionId(txnId)
                    .build();
            log.debug("[EscrowWebhook] Received webhook: eventType={}, txnId={}, webhookDTO={}", eventType, txnId,
                    webhookDTO);
            webhookHandler.processWebhookEvent(webhookDTO);

            log.info("[EscrowWebhook] Processed event '{}' for txnId={}", event, txnId);
            return ResponseEntity.ok("Received");

        } catch (TransactionNotFoundException e) {
            log.warn("[EscrowWebhook] Transaction not found: {}", e.getMessage());
            return ResponseEntity.ok("Received: Transaction not found");

        } catch (WebhookEventUnmappableException e) {
            log.warn("[EscrowWebhook] Invalid event type: {}", e.getMessage());
            return ResponseEntity.ok("Received: Invalid event");

        } catch (NullOrEmptyEscrowResponse e) {
            log.warn("[EscrowWebhook] Null or empty response: {}", e.getMessage());
            return ResponseEntity.badRequest().body("Error: Empty response from Escrow");

        } catch (Exception e) {
            log.error("[EscrowWebhook] Unexpected error: {}", e.getMessage(), e);
            return ResponseEntity.ok("Received with error");
        }
    }

    // Helper method
    private boolean isBlank(String str) {
        return str == null || str.isBlank();
    }

}