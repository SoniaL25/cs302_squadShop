package com.gb.payment.dto;

import java.util.List;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import lombok.*;

@Data
@AllArgsConstructor
public class PaymentRequestDTO {

    private String currency;
    private String description;
    private List<Item> items;
    private List<Party> parties;

    public record Party(
        String role, // "buyer", "seller", or "broker"
        String customer, // Customer email
        @JsonInclude(JsonInclude.Include.NON_NULL) EscrowAddress address,
        boolean agreed,
        @JsonProperty("lock_email") boolean lockEmail,
        boolean initiator) {
    }

    public record EscrowAddress(
        String line1,
        String city,
        String state,
        String country,
        @JsonProperty("post_code") String postCode) {
    }

    public record ScheduleItem(
        double amount,
        @JsonProperty("payer_customer") String payerCustomer,
        @JsonProperty("beneficiary_customer") String beneficiaryCustomer) {
    }

    public record Item(
        String title,
        String description,
        String type, // milestone, "general_merchandise", "domain_name", "motor_vehicle", etc.
        List<ScheduleItem> schedule,
        @JsonProperty("inspection_period") long inspectionPeriod,
        List<Fee> fees) {
    }

    public record Fee(
        String type, // "escrow"
        @JsonProperty("payer_customer") String payerCustomer,
        double split // 0.0 (seller pays all) to 1.0 (buyer pays all)
    ) {
    }

}
