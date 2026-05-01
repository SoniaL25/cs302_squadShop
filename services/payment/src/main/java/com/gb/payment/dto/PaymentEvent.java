package com.gb.payment.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

import lombok.Data;
import lombok.NoArgsConstructor;

@NoArgsConstructor
@Data
public class PaymentEvent {

    @JsonProperty("order_id")
    private String orderId;
    @JsonProperty("receiver_email")
    private String buyerEmail;
    @JsonProperty("amount")
    private Double amount; // optional for some events
    @JsonProperty("refund_amount")
    private Double refundAmount; // optional for some events
    @JsonProperty("receiver_name")
    private String receiverName = "Buyer"; // default value
    @JsonProperty("product_name")
    private String productName;

    public PaymentEvent(String orderId, String buyerEmail, Double amount) {
        this.orderId = orderId;
        this.buyerEmail = buyerEmail;
        this.amount = amount;
    }

    @Override
    public String toString() {
        return "PaymentEvent{" +
                "orderId='" + orderId + '\'' +
                ", buyerEmail='" + buyerEmail + '\'' +
                ", amount=" + amount +
                ", refundAmount=" + refundAmount +

                ", receiverName='" + receiverName + '\'' +
                ", productName='" + productName + '\'' +
                '}';
    }
}
