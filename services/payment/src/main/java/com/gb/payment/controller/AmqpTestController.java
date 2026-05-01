package com.gb.payment.controller;

import com.gb.payment.dto.PaymentEvent;
import com.gb.payment.service.amqp.PaymentEventPublisher;
import org.springframework.amqp.core.*;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import java.util.Properties;
import com.fasterxml.jackson.databind.ObjectMapper;

@RestController
public class AmqpTestController {

    @GetMapping("/test")
    public String simpleTest() {
        return "Controller is working!";
    }

    @GetMapping("/test-connection")
    public String testConnection() {
        if (rabbitAdmin == null) {
            return "RabbitMQ is disabled";
        }
        try {
            // Test connection by checking if exchange exists
            TopicExchange exchange = new TopicExchange("payment.exchange", true, false);
            rabbitAdmin.declareExchange(exchange);
            return "RabbitMQ connection successful! Exchange 'payment.exchange' accessible";
        } catch (Exception e) {
            e.printStackTrace();
            return "RabbitMQ connection failed: " + e.getMessage();
        }
    }
    

    @GetMapping("/test-exchange")
    public String testExchange() {
        try {
            TopicExchange exchange = new TopicExchange("payment.exchange", true, false);
            rabbitAdmin.declareExchange(exchange);
            return "Exchange 'payment.exchange' created/verified successfully!";
        } catch (Exception e) {
            e.printStackTrace();
            return "Exchange creation failed: " + e.getMessage();
        }
    }

    @GetMapping("/test-setup")
    public String testSetup() {
        try {
            TopicExchange exchange = new TopicExchange("payment.exchange", true, false);
            rabbitAdmin.declareExchange(exchange);
            
            Queue depositQueue = new Queue("deposit_queue", true);
            Queue deliverySuccessQueue = new Queue("delivery_success_queue", true);
            Queue deliveryFailQueue = new Queue("delivery_fail_queue", true);
            Queue transactionFailQueue = new Queue("transaction_fail_queue", true);
            Queue leaveGroupQueue = new Queue("leave_group_queue", true);
            
            rabbitAdmin.declareQueue(depositQueue);
            rabbitAdmin.declareQueue(deliverySuccessQueue);
            rabbitAdmin.declareQueue(deliveryFailQueue);
            rabbitAdmin.declareQueue(transactionFailQueue);
            rabbitAdmin.declareQueue(leaveGroupQueue);
            
            rabbitAdmin.declareBinding(BindingBuilder.bind(depositQueue).to(exchange).with("payment.deposit.held"));
            rabbitAdmin.declareBinding(BindingBuilder.bind(leaveGroupQueue).to(exchange).with("payment.deposit.refunded"));
            rabbitAdmin.declareBinding(BindingBuilder.bind(deliverySuccessQueue).to(exchange).with("payment.full.released"));
            rabbitAdmin.declareBinding(BindingBuilder.bind(deliveryFailQueue).to(exchange).with("payment.full.refunded"));
            rabbitAdmin.declareBinding(BindingBuilder.bind(transactionFailQueue).to(exchange).with("payment.full.held"));
            
            return "Complete RabbitMQ setup created successfully!";
        } catch (Exception e) {
            e.printStackTrace();
            return "Setup failed: " + e.getMessage();
        }
    }

    @GetMapping("/test-queues")
    public String testQueues() {
        try {
            Properties props = rabbitAdmin.getQueueProperties("deposit_queue");
            int messageCount = props != null ? (Integer) props.get("QUEUE_MESSAGE_COUNT") : -1;
            return "deposit_queue has " + messageCount + " messages";
        } catch (Exception e) {
            return "Queue check failed: " + e.getMessage();
        }
    }

    @GetMapping("/debug-message")
    public String debugMessage() {
        PaymentEvent event = createTestEvent("DEBUG", 99.0);
        return "Fields: OrderId=" + event.getOrderId() + 
               ", ReceiverEmail=" + event.getBuyerEmail() + 
               ", Amount=" + event.getAmount() + 
               ", ReceiverName=" + event.getReceiverName() + 
               ", ProductName=" + event.getProductName();
    }

    @GetMapping("/debug-json")
    public String debugJson() {
        try {
            PaymentEvent event = createTestEvent("DEBUG", 99.0);
            
            ObjectMapper mapper = new ObjectMapper();
            String actualJson = mapper.writeValueAsString(event);
            
            String correctJson = "{" +
                "\"OrderID\":\"" + event.getOrderId() + "\"," +
                "\"ReceiverEmail\":\"" + event.getBuyerEmail() + "\"," +
                "\"Amount\":" + event.getAmount() + "," +
                "\"ReceiverName\":\"" + event.getReceiverName() + "\"," +
                "\"ProductName\":\"" + event.getProductName() + "\"" +
                "}";
            
            return "Jackson JSON: " + actualJson + " | Expected JSON: " + correctJson;
        } catch (Exception e) {
            return "Error: " + e.getMessage();
        }
    }

    private final PaymentEventPublisher publisher;
    private final RabbitAdmin rabbitAdmin;

    public AmqpTestController(PaymentEventPublisher publisher, 
                         RabbitAdmin rabbitAdmin) {
        this.publisher = publisher;
        this.rabbitAdmin = rabbitAdmin;
    }

    @GetMapping("/test-deposit-held")
    public String testDepositHeld() {
        if (publisher == null) {
            return "RabbitMQ publisher is disabled";
        }
        try {
            PaymentEvent event = createTestEvent("DEPOSIT_HELD", 50.0);
            publisher.publishDepositHeld(event);
            return "Deposit Held message published!";
        } catch (Exception e) {
            e.printStackTrace();
            return "Error: " + e.getMessage();
        }
    }

    @GetMapping("/test-leave-group")
    public String testLeaveGroup() {
        PaymentEvent event = createTestEvent("LEAVE_GROUP", 50.0);
        publisher.publishLeaveGroup(event);
        return "Leave Group message published!";
    }

    @GetMapping("/test-delivery-success")
    public String testDeliverySuccess() {
        PaymentEvent event = createTestEvent("DELIVERY_SUCCESS", 200.0);
        publisher.publishDeliverySuccess(event);
        return "Delivery Success message published!";
    }

    @GetMapping("/test-delivery-fail")
    public String testDeliveryFail() {
        PaymentEvent event = createTestEvent("DELIVERY_FAIL", 200.0);
        publisher.publishDeliveryFail(event);
        return "Delivery Fail message published!";
    }

    @GetMapping("/test-transaction-fail")
    public String testTransactionFail() {
        PaymentEvent event = createTestEvent("TRANSACTION_FAIL", 200.0);
        publisher.publishTransactionFail(event);
        return "Transaction Fail message published!";
    }

    @GetMapping("/test-all")
    public String testAll() {
        testDepositHeld();
        testLeaveGroup();
        testDeliverySuccess();
        testDeliveryFail();
        testTransactionFail();
        return "All 5 message types published!";
    }

    @GetMapping("/test-email-to-buyer")
    public String testEmailToBuyer() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("ORDER-" + System.currentTimeMillis());
        event.setBuyerEmail("durgabgf@gmail.com"); // Email goes to buyer
        event.setAmount(100.0);
        event.setReceiverName("Durga");
        event.setProductName("Korean Oranges");
        
        publisher.publishDepositHeld(event);
        return "Email sent to buyer: durgabgf@gmail.com";
    }

    @GetMapping("/test-email-bcc-self")
    public String testEmailBccSelf() {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("ORDER-" + System.currentTimeMillis());
        event.setBuyerEmail(""); // Empty = BCC to self
        event.setAmount(100.0);
        event.setReceiverName("Durga");
        event.setProductName("Korean Oranges");
        
        publisher.publishDepositHeld(event);
        return "Email BCC'd to yourself (empty receiver_email)";
    }

    private PaymentEvent createTestEvent(String eventType, double amount) {
        PaymentEvent event = new PaymentEvent();
        event.setOrderId("ORDER-" + System.currentTimeMillis());
        event.setBuyerEmail("durgabgf@gmail.com"); // Empty = BCC to self
        event.setAmount(amount);
        event.setRefundAmount(amount);
        event.setReceiverName("Durga");
        event.setProductName("Korean Oranges");
        
        System.out.println("Creating event: OrderId=" + event.getOrderId() + 
                          ", Email=" + event.getBuyerEmail() + 
                          ", Amount=" + event.getAmount() + 
                          ", Name=" + event.getReceiverName() + 
                          ", Product=" + event.getProductName());
        return event;
    }
}