package com.gb.payment.exception;

// import org.springframework.http.HttpStatus;
// import org.springframework.web.bind.annotation.ResponseStatus;

public class EscrowClientException extends RuntimeException {
    
    private static final long serialVersionUID = 1L;

    public EscrowClientException(String msg) {
        super(msg);
    }
}
