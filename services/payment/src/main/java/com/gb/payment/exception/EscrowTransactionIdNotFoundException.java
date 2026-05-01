package com.gb.payment.exception;

public class EscrowTransactionIdNotFoundException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public EscrowTransactionIdNotFoundException(String txnId) {
        super("Cannot find Transaction with id " + txnId);
    }
}
