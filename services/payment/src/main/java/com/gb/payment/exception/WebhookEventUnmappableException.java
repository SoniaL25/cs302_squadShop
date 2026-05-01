package com.gb.payment.exception;

public class WebhookEventUnmappableException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public WebhookEventUnmappableException(String event) {
        super("Cannot map " + event + " to any transaction status.");
    }
}
