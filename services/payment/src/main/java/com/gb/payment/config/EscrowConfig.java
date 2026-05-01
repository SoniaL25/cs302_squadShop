package com.gb.payment.config;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
public class EscrowConfig {

    @Bean
    @Qualifier("escrowClient")
    public WebClient escrowWebClient(EscrowProperties props) {

        return WebClient.builder()
                .baseUrl(props.getBaseUrl())
                .defaultHeader(HttpHeaders.ACCEPT, MediaType.APPLICATION_JSON_VALUE)
                .build();
    }

    @Bean
    @Qualifier("integratorHelperClient")
    public WebClient integratorHelperWebClient(EscrowProperties props) {

        return WebClient.builder()
                .baseUrl("https://integrationhelper.escrow-sandbox.com/v1")
                .defaultHeader(HttpHeaders.ACCEPT, MediaType.APPLICATION_JSON_VALUE)
                .build();
    }
}
