package com.gb.payment.enums;

public enum TransactionStatus {
    // initial state
    CREATED,

    // payment
    PENDING_PAY,
    PAID,

    // refund
    PENDING_REFUND,
    REFUNDED,

    // delivery
    DELIVERED,

    // release
    PENDING_RELEASE,
    RELEASED,

    // cancellation
    PENDING_CANCEL,
    CANCELLED,

    // failure
    FAILED

}