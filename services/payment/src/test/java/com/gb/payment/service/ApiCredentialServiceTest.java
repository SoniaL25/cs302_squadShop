package com.gb.payment.service;

import com.gb.payment.config.EscrowProperties;
import com.gb.payment.exception.EscrowApiKeyNotFoundException;
import com.gb.payment.model.ApiCredential;
import com.gb.payment.repo.ApiCredentialRepository;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import java.util.Optional;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class ApiCredentialServiceTest {

    @Mock
    private ApiCredentialRepository credRepo;
    @Mock
    private EscrowProperties props;

    @InjectMocks
    private ApiCredentialService apiCredentialService;

    @Test
    void getApiKey_WithValidEmail_ShouldReturnApiKey() {
        ApiCredential credential = new ApiCredential();
        credential.setApiKey("test-api-key");
        when(credRepo.findByEmail("test@example.com")).thenReturn(Optional.of(credential));

        String result = apiCredentialService.getApiKey("test@example.com");

        assertEquals("test-api-key", result);
    }

    @Test
    void getApiKey_WithInvalidEmail_ShouldThrowException() {
        when(credRepo.findByEmail("invalid@example.com")).thenReturn(Optional.empty());

        assertThrows(EscrowApiKeyNotFoundException.class, 
            () -> apiCredentialService.getApiKey("invalid@example.com"));
    }

    @Test
    void getBrokerAuthHeaderValue_ShouldReturnEncodedAuth() {
        when(props.getEmail()).thenReturn("broker@test.com");
        when(props.getApiKey()).thenReturn("broker-key");

        String result = apiCredentialService.getBrokerAuthHeaderValue();

        assertTrue(result.startsWith("Basic "));
        assertNotNull(result);
    }

    @Test
    void getCustomAuthHeaderValue_ShouldReturnEncodedAuth() {
        ApiCredential credential = new ApiCredential();
        credential.setApiKey("custom-key");
        when(credRepo.findByEmail("custom@test.com")).thenReturn(Optional.of(credential));

        String result = apiCredentialService.getCustomAuthHeaderValue("custom@test.com");

        assertTrue(result.startsWith("Basic "));
        assertNotNull(result);
    }
}