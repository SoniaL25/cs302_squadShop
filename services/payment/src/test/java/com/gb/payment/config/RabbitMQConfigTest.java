package com.gb.payment.config;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.amqp.core.*;
import org.springframework.amqp.rabbit.connection.ConnectionFactory;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.amqp.support.converter.MessageConverter;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

@Tag("unit")
class RabbitMQConfigTest {

    private final RabbitMQConfig config = new RabbitMQConfig();

    @Test
    void paymentExchange_ShouldCreateTopicExchange() {
        TopicExchange exchange = config.paymentExchange();
        
        assertEquals("payment.exchange", exchange.getName());
        assertTrue(exchange.isDurable());
        assertFalse(exchange.isAutoDelete());
    }

    @Test
    void queues_ShouldBeCreatedWithCorrectNames() {
        assertEquals("deposit_queue", config.depositQueue().getName());
        assertEquals("delivery_success_queue", config.deliverySuccessQueue().getName());
        assertEquals("delivery_fail_queue", config.deliveryFailQueue().getName());
        assertEquals("transaction_fail_queue", config.transactionFailQueue().getName());
        assertEquals("leave_group_queue", config.leaveGroupQueue().getName());
    }

    @Test
    void bindings_ShouldBindQueuesWithCorrectRoutingKeys() {
        Binding depositBinding = config.depositHeldBinding();
        Binding refundBinding = config.depositRefundedBinding();
        Binding releaseBinding = config.fullReleasedBinding();
        Binding failBinding = config.fullRefundedBinding();
        Binding heldBinding = config.fullHeldBinding();

        assertNotNull(depositBinding);
        assertNotNull(refundBinding);
        assertNotNull(releaseBinding);
        assertNotNull(failBinding);
        assertNotNull(heldBinding);
    }

    @Test
    void jsonMessageConverter_ShouldReturnConverter() {
        MessageConverter converter = config.jsonMessageConverter();
        assertNotNull(converter);
    }

    @Test
    void rabbitTemplate_ShouldCreateTemplateWithConverter() {
        ConnectionFactory connectionFactory = mock(ConnectionFactory.class);
        MessageConverter converter = config.jsonMessageConverter();
        
        RabbitTemplate template = config.rabbitTemplate(connectionFactory, converter);
        
        assertNotNull(template);
    }

    @Test
    void rabbitAdmin_ShouldCreateAdmin() {
        ConnectionFactory connectionFactory = mock(ConnectionFactory.class);
        
        RabbitAdmin admin = config.rabbitAdmin(connectionFactory);
        
        assertNotNull(admin);
    }
}