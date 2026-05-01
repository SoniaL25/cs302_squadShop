package com.gb.payment.exception;

import java.util.Optional;

public class EscrowRateLimitException extends RuntimeException {
    private final String retryAfter;
    private final String responseBody;

    public EscrowRateLimitException(String retryAfter, String responseBody) {
        super("Rate limit exceeded. Retry-After: " + retryAfter + ". Response: " + responseBody);
        this.retryAfter = retryAfter;
        this.responseBody = responseBody;
    }

    public Optional<Long> getRetryAfterSeconds() {
        if (retryAfter == null) {
            return Optional.empty();
        }
        try {
            return Optional.of(Long.parseLong(retryAfter));
        } catch (NumberFormatException ex) {
            return Optional.empty();
        }
    }

    public String getResponseBody() {
        return responseBody;
    }
}