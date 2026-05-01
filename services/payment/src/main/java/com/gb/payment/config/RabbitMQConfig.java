package com.gb.payment.config;



import org.springframework.amqp.core.*;
import org.springframework.amqp.rabbit.connection.CachingConnectionFactory;
import org.springframework.amqp.rabbit.connection.ConnectionFactory;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.amqp.support.converter.Jackson2JsonMessageConverter;
import org.springframework.amqp.support.converter.MessageConverter;
import org.springframework.amqp.rabbit.config.SimpleRabbitListenerContainerFactory;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import com.fasterxml.jackson.databind.ObjectMapper;


/* 
 * Exchanges:
 *   - payment.exchange (TopicExchange): payment service publishes updates like
 *       - payment.deposit.held
 *       - payment.deposit.refunded
 *       - payment.full.released
 *       - payment.full.refunded
 *
 * Queues:
 *   - payment.delivery.queue: for Payment Service to consume Delivery events
 */

@Configuration
public class RabbitMQConfig {

    // Exchange (already used in publisher)
    public static final String PAYMENT_EXCHANGE = "payment.exchange";

    // Queues that Notification Service expects
    public static final String DEPOSIT_QUEUE = "deposit_queue";
    public static final String DELIVERY_SUCCESS_QUEUE = "delivery_success_queue";
    public static final String DELIVERY_FAIL_QUEUE = "delivery_fail_queue";
    public static final String TRANSACTION_FAIL_QUEUE = "transaction_fail_queue";
    public static final String LEAVE_GROUP_QUEUE = "leave_group_queue"; // optional if needed

    // Routing keys already used in PaymentEventPublisher
    public static final String PAYMENT_DEPOSIT_HELD_KEY = "payment.deposit.held";
    public static final String PAYMENT_DEPOSIT_REFUNDED_KEY = "payment.deposit.refunded";
    public static final String PAYMENT_FULL_HELD_KEY = "payment.full.held";
    public static final String PAYMENT_FULL_RELEASED_KEY = "payment.full.released";
    public static final String PAYMENT_FULL_REFUNDED_KEY = "payment.full.refunded";


     // ✅ --- AmazonMQ ConnectionFactory ---
    @Bean
     public ConnectionFactory connectionFactory() {
        String host = System.getenv().getOrDefault("RABBITMQ_HOST", "rabbitmq");
        int port = Integer.parseInt(System.getenv().getOrDefault("RABBITMQ_PORT", "5671"));
        String username = System.getenv().getOrDefault("RABBITMQ_USERNAME", "guest");
        String password = System.getenv().getOrDefault("RABBITMQ_PASSWORD", "guest");

        CachingConnectionFactory factory = new CachingConnectionFactory();
        factory.setHost(host);
        factory.setPort(port);
        factory.setUsername(username);
        factory.setPassword(password);

        // ✅ Enable SSL only when explicitly required (for AmazonMQ)
        boolean sslEnabled = Boolean.parseBoolean(System.getenv().getOrDefault("RABBITMQ_SSL_ENABLED", "false"));
        if (sslEnabled) {
            try {
                factory.getRabbitConnectionFactory().useSslProtocol();
                factory.getRabbitConnectionFactory().enableHostnameVerification();
                System.out.println("[RabbitMQ] SSL enabled (port " + port + ")");
            } catch (Exception e) {
                e.printStackTrace();
            }
        } else {
            System.out.println("[RabbitMQ] SSL disabled (plain AMQP)");
        }

        return factory;
    }

    
    // Create exchange
    @Bean
    public TopicExchange paymentExchange() {
        return new TopicExchange(PAYMENT_EXCHANGE, true, false);
    }

    // Reference existing queues (created by notification service)
    @Bean
    public Queue depositQueue() {
        return new Queue(DEPOSIT_QUEUE, true);
    }

    @Bean
    public Queue deliverySuccessQueue() {
        return new Queue(DELIVERY_SUCCESS_QUEUE, true);
    }

    @Bean
    public Queue deliveryFailQueue() {
        return new Queue(DELIVERY_FAIL_QUEUE, true);
    }

    @Bean
    public Queue transactionFailQueue() {
        return new Queue(TRANSACTION_FAIL_QUEUE, true);
    }

    @Bean
    public Queue leaveGroupQueue() {
        return new Queue(LEAVE_GROUP_QUEUE, true);
    }

    // Bindings: which routing key goes to which queue
    @Bean
    public Binding depositHeldBinding() {
        return BindingBuilder.bind(depositQueue())
                .to(paymentExchange())
                .with(PAYMENT_DEPOSIT_HELD_KEY);
    }

    @Bean
    public Binding depositRefundedBinding() {
        return BindingBuilder.bind(leaveGroupQueue())
                .to(paymentExchange())
                .with(PAYMENT_DEPOSIT_REFUNDED_KEY);
    }

    @Bean
    public Binding fullReleasedBinding() {
        return BindingBuilder.bind(deliverySuccessQueue())
                .to(paymentExchange())
                .with(PAYMENT_FULL_RELEASED_KEY);
    }

    @Bean
    public Binding fullRefundedBinding() {
        return BindingBuilder.bind(deliveryFailQueue())
                .to(paymentExchange())
                .with(PAYMENT_FULL_REFUNDED_KEY);
    }

    @Bean
    public Binding fullHeldBinding() {
        return BindingBuilder.bind(transactionFailQueue())
                .to(paymentExchange())
                .with(PAYMENT_FULL_HELD_KEY);
    }

    @Bean
    public MessageConverter jsonMessageConverter() {
        ObjectMapper mapper = new ObjectMapper();
        return new Jackson2JsonMessageConverter(mapper);
    }

    @Bean
    public RabbitTemplate rabbitTemplate(ConnectionFactory connectionFactory, MessageConverter messageConverter) {
        RabbitTemplate template = new RabbitTemplate(connectionFactory);
        template.setMessageConverter(messageConverter);
        return template;
    }

    @Bean
    public RabbitAdmin rabbitAdmin(ConnectionFactory connectionFactory) {
        RabbitAdmin admin = new RabbitAdmin(connectionFactory);
        admin.setAutoStartup(true);
        return admin;
    }

    @Bean
    public SimpleRabbitListenerContainerFactory rabbitListenerContainerFactory(ConnectionFactory connectionFactory) {
        SimpleRabbitListenerContainerFactory factory = new SimpleRabbitListenerContainerFactory();
        factory.setConnectionFactory(connectionFactory);
        factory.setMessageConverter(jsonMessageConverter());
        return factory;
    }
}
