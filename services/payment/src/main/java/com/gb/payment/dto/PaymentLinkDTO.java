package com.gb.payment.dto;

import lombok.*;

@Data
@AllArgsConstructor
@NoArgsConstructor
@Builder
public class PaymentLinkDTO {
    private String link;
    private String transactionId;
}
