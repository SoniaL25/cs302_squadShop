package com.gb.payment.service.amqp;

import com.gb.payment.config.RabbitMQConfig;
import com.gb.payment.dto.PaymentEvent;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class PaymentEventPublisherTest {

    @Mock
    private RabbitTemplate rabbitTemplate;

    @InjectMocks
    private PaymentEventPublisher publisher;

    @Test
    void publishDepositHeld_ShouldSendMessage() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("order123");

        publisher.publishDepositHeld(event);

        verify(rabbitTemplate).convertAndSend(
            RabbitMQConfig.PAYMENT_EXCHANGE, 
            RabbitMQConfig.PAYMENT_DEPOSIT_HELD_KEY, 
            event
        );
    }

    @Test
    void publishLeaveGroup_ShouldSendMessage() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("order123");

        publisher.publishLeaveGroup(event);

        verify(rabbitTemplate).convertAndSend(
            RabbitMQConfig.PAYMENT_EXCHANGE, 
            RabbitMQConfig.PAYMENT_DEPOSIT_REFUNDED_KEY, 
            event
        );
    }

    @Test
    void publishDeliverySuccess_ShouldSendMessage() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("order123");

        publisher.publishDeliverySuccess(event);

        verify(rabbitTemplate).convertAndSend(
            RabbitMQConfig.PAYMENT_EXCHANGE, 
            RabbitMQConfig.PAYMENT_FULL_RELEASED_KEY, 
            event
        );
    }

    @Test
    void publishDeliveryFail_ShouldSendMessage() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("order123");

        publisher.publishDeliveryFail(event);

        verify(rabbitTemplate).convertAndSend(
            RabbitMQConfig.PAYMENT_EXCHANGE, 
            RabbitMQConfig.PAYMENT_FULL_REFUNDED_KEY, 
            event
        );
    }

    @Test
    void publishTransactionFail_ShouldSendMessage() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("order123");

        publisher.publishTransactionFail(event);

        verify(rabbitTemplate).convertAndSend(
            RabbitMQConfig.PAYMENT_EXCHANGE, 
            RabbitMQConfig.PAYMENT_FULL_HELD_KEY, 
            event
        );
    }
}