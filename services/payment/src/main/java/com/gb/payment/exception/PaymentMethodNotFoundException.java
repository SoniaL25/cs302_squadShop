package com.gb.payment.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.NOT_FOUND)
public class PaymentMethodNotFoundException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public PaymentMethodNotFoundException(String role, String method) {
        super("Payment method '" + method + "' not found for role '" + role + "'.");
    }

    
}