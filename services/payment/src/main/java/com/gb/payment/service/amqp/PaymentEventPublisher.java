package com.gb.payment.service.amqp;

import com.gb.payment.config.RabbitMQConfig;
import com.gb.payment.dto.PaymentEvent;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.stereotype.Component;


@Component
public class PaymentEventPublisher {

    private final RabbitTemplate rabbitTemplate;

    public PaymentEventPublisher(RabbitTemplate rabbitTemplate) {
        this.rabbitTemplate = rabbitTemplate;
    }

    private void publish(String exchangeName, String routingKey, PaymentEvent event) {
        System.out.printf("[AMQP] Publishing to exchange: %s, routing key: %s, event: %s%n", exchangeName, routingKey, event);
        try {
            rabbitTemplate.convertAndSend(exchangeName, routingKey, event);
            System.out.println("[AMQP] Message sent successfully!");
        } catch (Exception e) {
            System.err.println("[AMQP] Failed to send message: " + e.getMessage());
            e.printStackTrace();
        }
    }

    // --- Deposit events ---
    public void publishDepositHeld(PaymentEvent event) {
        publish(RabbitMQConfig.PAYMENT_EXCHANGE, RabbitMQConfig.PAYMENT_DEPOSIT_HELD_KEY, event);
    }

    // --- Leave group (deposit refunded) ---
    public void publishLeaveGroup(PaymentEvent event) {
        publish(RabbitMQConfig.PAYMENT_EXCHANGE, RabbitMQConfig.PAYMENT_DEPOSIT_REFUNDED_KEY, event);
    }

    // --- Delivery events ---
    public void publishDeliverySuccess(PaymentEvent event) {
        publish(RabbitMQConfig.PAYMENT_EXCHANGE, RabbitMQConfig.PAYMENT_FULL_RELEASED_KEY, event);
    }

    public void publishDeliveryFail(PaymentEvent event) {
        publish(RabbitMQConfig.PAYMENT_EXCHANGE, RabbitMQConfig.PAYMENT_FULL_REFUNDED_KEY, event);
    }

    // --- Transaction fail ---
    public void publishTransactionFail(PaymentEvent event) {
        publish(RabbitMQConfig.PAYMENT_EXCHANGE, RabbitMQConfig.PAYMENT_FULL_HELD_KEY, event);
    }
}