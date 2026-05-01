package com.gb.payment.enums;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonValue;

public enum EscrowAction {
    ACCEPT("accept"),
    ACCEPT_RETURN("accept_return"),
    REJECT("reject"),
    REJECT_RETURN("reject_return"),
    SHIP("ship"),
    SHIP_RETURN("ship_return"),
    RECEIVE("receive"),
    RECEIVE_RETURN("receive_return");

    private final String value;

    // ✅ Constructor must match the enum name
    EscrowAction(String value) {
        this.value = value;
    }

    @JsonValue // Used during JSON serialization
    public String getValue() {
        return value;
    }

    @JsonCreator // Used during JSON deserialization
    public static EscrowAction fromValue(String value) {
        for (EscrowAction action : EscrowAction.values()) {
            if (action.value.equalsIgnoreCase(value)) {
                return action;
            }
        }
        throw new IllegalArgumentException("Unknown value: " + value);
    }

    /* === SHARED METHODS === */
    public static String getPastTense(EscrowAction action) {
        switch (action) {
            case ACCEPT: return "accepted";
            case ACCEPT_RETURN: return "accepted_returned";
            case REJECT: return "rejected";
            case REJECT_RETURN: return "rejected_returned";
            case SHIP: return "shipped";
            case SHIP_RETURN: return "shipped_returned";
            case RECEIVE: return "received";
            case RECEIVE_RETURN: return "received_returned";
            default: return action.name().toLowerCase();
        }
    }

}