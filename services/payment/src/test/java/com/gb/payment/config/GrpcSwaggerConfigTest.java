package com.gb.payment.config;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

@Tag("unit")
class GrpcSwaggerConfigTest {

    @Test
    void configurationClass_ShouldBeInstantiable() {
        GrpcSwaggerConfig config = new GrpcSwaggerConfig();
        assertNotNull(config);
    }
}