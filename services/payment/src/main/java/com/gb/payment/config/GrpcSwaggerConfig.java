package com.gb.payment.config;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Contact;
import io.swagger.v3.oas.annotations.info.Info;
import io.swagger.v3.oas.annotations.info.License;
import io.swagger.v3.oas.annotations.servers.Server;
import org.springframework.context.annotation.Configuration;

@Configuration
@OpenAPIDefinition(
    info = @Info(
        title = "Payment Service - gRPC API",
        version = "1.0.0",
        description = "gRPC API for payment service operations.",
        contact = @Contact(
            name = "CS302 G2T4",
            url = "Your Website",
            email = "sonia.lim.2023@scis.smu.edu.sg"
        ),
        license = @License(
            name = "Apache License 2.0",
            url = "NA"
        )
    )
)
public class GrpcSwaggerConfig {
    // Configuration is done via annotations
}