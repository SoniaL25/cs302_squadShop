package com.gb.payment.exception;

public class NullOrEmptyEscrowResponse extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public NullOrEmptyEscrowResponse() {
        super("Escrow response is null or empty.");
    }
}
