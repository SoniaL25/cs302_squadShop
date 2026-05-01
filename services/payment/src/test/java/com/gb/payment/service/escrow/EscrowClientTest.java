package com.gb.payment.service.escrow;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.mockito.Mock;
import org.mockito.MockitoAnnotations;

@Tag("unit")
class EscrowClientTest {

    @Mock
    private EscrowClient escrowClient;

    @BeforeEach
    void setUp() {
        MockitoAnnotations.openMocks(this);
    }

    @Test
    void testEscrowClient() {
        // TODO: Add test cases for EscrowClient methods
    }

}
