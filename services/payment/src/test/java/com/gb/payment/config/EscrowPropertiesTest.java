package com.gb.payment.config;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

@Tag("unit")
class EscrowPropertiesTest {

    @Test
    void settersAndGetters_ShouldWorkCorrectly() {
        EscrowProperties properties = new EscrowProperties();
        
        properties.setBaseUrl("https://api.escrow.com");
        properties.setEmail("test@example.com");
        properties.setApiKey("test-api-key");

        assertEquals("https://api.escrow.com", properties.getBaseUrl());
        assertEquals("test@example.com", properties.getEmail());
        assertEquals("test-api-key", properties.getApiKey());
    }
}