package com.gb.payment.dto;

import java.time.Instant;

import lombok.Data;
import lombok.NoArgsConstructor;

@NoArgsConstructor
@Data
public class DeliveryEvent {

    private boolean deliverySuccess;
    private Long groupBuyId;
    private Instant createdAt;

    public DeliveryEvent(boolean deliverySuccess, Long groupBuyId) {
        this.deliverySuccess = deliverySuccess;
        this.groupBuyId = groupBuyId;
        this.createdAt = Instant.now();
    }
    
}
