package com.gb.payment.exception;

import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(EscrowRateLimitException.class)
    public ResponseEntity<String> handleRateLimit(EscrowRateLimitException ex) {
        log.error("Escrow rate limit hit: {}", ex.getMessage());
        HttpHeaders headers = new HttpHeaders();
        ex.getRetryAfterSeconds().ifPresent(s -> headers.add("Retry-After", String.valueOf(s)));
        return ResponseEntity.status(HttpStatus.TOO_MANY_REQUESTS).headers(headers).body(ex.getMessage());
    }

    @ExceptionHandler(EscrowServerException.class)
    public ResponseEntity<String> handleEscrowServer(EscrowServerException ex) {
        log.error("Escrow server error: {}", ex.getMessage(), ex);
        return ResponseEntity.status(HttpStatus.BAD_GATEWAY).body(ex.getMessage());
    }

    @ExceptionHandler(EscrowClientException.class)
    public ResponseEntity<String> handleEscrowClient(EscrowClientException ex) {
        log.error("Escrow client error: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(ex.getMessage());
    }

    @ExceptionHandler(MissingSellerDisbursementMethodException.class)
    public ResponseEntity<String> handleMissingDisbursement(MissingSellerDisbursementMethodException ex) {
        log.error("Missing seller disbursement method: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.UNPROCESSABLE_ENTITY).body(ex.getMessage());
    }

    @ExceptionHandler(PaymentMethodNotFoundException.class)
    public ResponseEntity<String> handlePaymentMethodNotFound(PaymentMethodNotFoundException ex) {
        log.error("Payment method not found: {}", ex.getMessage());
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(ex.getMessage());
    }

    @ExceptionHandler(NullOrEmptyEscrowResponse.class)
    public ResponseEntity<String> handleNullEscrowResponse(NullOrEmptyEscrowResponse ex) {
        log.error("Null/empty response from Escrow: {}", ex.getMessage(), ex);
        return ResponseEntity.status(HttpStatus.BAD_GATEWAY).body(ex.getMessage());
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handleGeneric(Exception ex) {
        log.error("Unhandled exception: {}", ex.getMessage(), ex);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(ex.getMessage());
    }
}