package com.gb.payment.config;

import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
public class RabbitMQInitializer implements CommandLineRunner {

    private final RabbitAdmin rabbitAdmin;
    private final RabbitMQConfig config;

    public RabbitMQInitializer(RabbitAdmin rabbitAdmin, RabbitMQConfig config) {
        this.rabbitAdmin = rabbitAdmin;
        this.config = config;
    }

    @Override
    public void run(String... args) throws Exception {
        // Ensure exchange and bindings exist
        rabbitAdmin.declareExchange(config.paymentExchange());
        rabbitAdmin.declareBinding(config.depositHeldBinding());
        rabbitAdmin.declareBinding(config.depositRefundedBinding());
        rabbitAdmin.declareBinding(config.fullReleasedBinding());
        rabbitAdmin.declareBinding(config.fullRefundedBinding());
        rabbitAdmin.declareBinding(config.fullHeldBinding());
        System.out.println("[RabbitMQ] Exchange and bindings declared successfully");
    }
}