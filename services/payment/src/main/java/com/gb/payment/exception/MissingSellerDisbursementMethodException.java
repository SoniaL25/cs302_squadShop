package com.gb.payment.exception;

public class MissingSellerDisbursementMethodException extends RuntimeException{
    
    private static final long serialVersionUID = 1L;

    public MissingSellerDisbursementMethodException(String txnId, String sellerEmail) {
        super("Cannot find Seller '" + sellerEmail + "' Disbursement Method for Transaction with id " + txnId);
    }
}
