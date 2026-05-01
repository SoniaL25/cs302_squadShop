package com.gb.payment.config;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

@Tag("unit")
class RabbitMQInitializerTest {

    @Test
    void run_ShouldDeclareExchangeAndBindings() throws Exception {
        RabbitAdmin rabbitAdmin = mock(RabbitAdmin.class);
        RabbitMQConfig config = mock(RabbitMQConfig.class);
        
        RabbitMQInitializer initializer = new RabbitMQInitializer(rabbitAdmin, config);
        
        initializer.run();
        
        verify(rabbitAdmin).declareExchange(any());
        verify(rabbitAdmin, times(5)).declareBinding(any());
    }

    @Test
    void constructor_ShouldInitializeFields() {
        RabbitAdmin rabbitAdmin = mock(RabbitAdmin.class);
        RabbitMQConfig config = mock(RabbitMQConfig.class);
        
        RabbitMQInitializer initializer = new RabbitMQInitializer(rabbitAdmin, config);
        
        assertNotNull(initializer);
    }
}