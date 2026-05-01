package com.gb.payment.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.NOT_FOUND)
public class TransactionNotFoundException extends RuntimeException{

    private static final long serialVersionUID = 1L;

    public TransactionNotFoundException(Long gbId) {
        super("Internal Database: Transaction not found on group buy #" + gbId.toString());
    }

    public TransactionNotFoundException(Long gbId, String buyerEmail) {
        super("Internal Database: Transaction not found on group buy #" + gbId.toString() + " for buyer " + buyerEmail);
    }

     public TransactionNotFoundException(String escrowTxnId) {
        super("Internal Database: Transaction not found on escrow #" + escrowTxnId);
    }
}
