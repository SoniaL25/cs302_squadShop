package com.gb.payment.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.NOT_FOUND)
public class EscrowApiKeyNotFoundException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public EscrowApiKeyNotFoundException(String email) {
        super("Escrow API key not found for email: " + email);
    }

    
}