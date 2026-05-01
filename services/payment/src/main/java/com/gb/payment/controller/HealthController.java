package com.gb.payment.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HealthController {
    
    @GetMapping("/health")
    public String health() {
        return "Payment service is running!";
    }

    // Dummy health endpoint for ALB
    @GetMapping({"/healthz", "/payment/healthz"})
    public ResponseEntity<String> healthz() {
        return ResponseEntity.ok("OK");
    }
    @GetMapping("/")
    public String root() {
        return "Payment Service API - Go to /swagger-ui/index.html for API docs";
    }
}