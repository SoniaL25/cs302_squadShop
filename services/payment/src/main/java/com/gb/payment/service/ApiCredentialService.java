package com.gb.payment.service;

import com.gb.payment.config.EscrowProperties;
import com.gb.payment.exception.EscrowApiKeyNotFoundException;
import com.gb.payment.model.ApiCredential;
import com.gb.payment.repo.ApiCredentialRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.nio.charset.StandardCharsets;
import java.util.Base64;

@Service
@Slf4j
@RequiredArgsConstructor
public class ApiCredentialService {
    
    private final ApiCredentialRepository  credRepo;
    private final Base64.Encoder base64Encoder = Base64.getEncoder();
    private final EscrowProperties props;

    @Transactional(readOnly = true)
    public String getApiKey(String email) {
        return credRepo.findByEmail(email)
                .map(ApiCredential::getApiKey)
                .orElseThrow(() -> new EscrowApiKeyNotFoundException(email));
    }

    public String getBrokerAuthHeaderValue() {
        log.info("[ApiCredentialService] Retrieved API key for broker email");
        String authString = "Basic " + base64Encoder.encodeToString((props.getEmail() + ":" + props.getApiKey()).getBytes(StandardCharsets.UTF_8));
        return authString;
    }

    @Transactional(readOnly = true)
    public String getCustomAuthHeaderValue(String email) {
        String apiKey = getApiKey(email);
        log.info("[ApiCredentialService] Retrieved API key for email: '{}'", email);
        String authString = "Basic " + base64Encoder.encodeToString((email + ":" + apiKey).getBytes(StandardCharsets.UTF_8));
        return authString;
    }
}