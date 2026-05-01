package com.gb.payment.exception;

public class EscrowServerException extends RuntimeException{

    private static final long serialVersionUID = 1L;

    public EscrowServerException(String msg) {
        super(msg);
    }
}
