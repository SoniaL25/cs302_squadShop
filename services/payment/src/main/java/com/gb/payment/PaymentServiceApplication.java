package com.gb.payment;

import jakarta.annotation.PostConstruct;
import org.springframework.amqp.rabbit.annotation.EnableRabbit;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.actuate.autoconfigure.security.servlet.ManagementWebSecurityAutoConfiguration;

@EnableRabbit
@SpringBootApplication(
        exclude = {
                ManagementWebSecurityAutoConfiguration.class
        }
)
public class PaymentServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(PaymentServiceApplication.class, args);
    }

    // ✅ Step 2: Print the active Spring profile at startup (helps verify ECS profile loading)
    @PostConstruct
    public void init() {
        String profile = System.getProperty("spring.profiles.active");
        if (profile == null) {
            profile = "default (no active profile)";
        }
        System.out.println("🔧 Loaded profile: " + profile);
    }
}