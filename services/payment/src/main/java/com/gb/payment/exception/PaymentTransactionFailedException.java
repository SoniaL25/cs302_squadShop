package com.gb.payment.exception;

import com.gb.payment.enums.TransactionType;

public class PaymentTransactionFailedException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public PaymentTransactionFailedException(Long gbId, String buyerEmail, String action) {
        super("Failed to " + action + " payment transaction for group buy id " + gbId + " and buyer email " + buyerEmail + " of type " + TransactionType.DEPOSIT);
    }
}
