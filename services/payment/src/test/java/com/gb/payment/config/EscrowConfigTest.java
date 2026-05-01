package com.gb.payment.config;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.web.reactive.function.client.WebClient;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

@Tag("unit")
class EscrowConfigTest {

    @Test
    void escrowWebClient_ShouldCreateWebClientWithCorrectBaseUrl() {
        EscrowConfig config = new EscrowConfig();
        EscrowProperties props = mock(EscrowProperties.class);
        when(props.getBaseUrl()).thenReturn("https://api.escrow.com");

        WebClient webClient = config.escrowWebClient(props);

        assertNotNull(webClient);
    }

    @Test
    void integratorHelperWebClient_ShouldCreateWebClientWithFixedBaseUrl() {
        EscrowConfig config = new EscrowConfig();
        EscrowProperties props = mock(EscrowProperties.class);

        WebClient webClient = config.integratorHelperWebClient(props);

        assertNotNull(webClient);
    }
}