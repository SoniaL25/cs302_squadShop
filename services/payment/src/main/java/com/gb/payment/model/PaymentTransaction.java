package com.gb.payment.model;

import java.time.OffsetDateTime;

import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;

@Entity
@Data
@NoArgsConstructor
@Table(name = "payment_transactions")
public class PaymentTransaction {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long groupBuyId;
    private String escrowTransactionId;
    private TransactionType transactionType;
    private String currency;
    private String buyerEmail;
    private String sellerEmail;
    private double amount; // deposit or refund
    private String itemName;

    @Enumerated(EnumType.STRING)
    private TransactionStatus status;

    @Column(name = "created_at", columnDefinition = "TIMESTAMP WITH TIME ZONE")
    private OffsetDateTime createdAt;
    @Column(name = "updated_at", columnDefinition = "TIMESTAMP WITH TIME ZONE")
    private OffsetDateTime updatedAt;

    // Constructor    
    public PaymentTransaction(Long groupBuyId, String escrowTransactionId, TransactionType transactionType, String currency, String itemName,
            String buyerEmail, String sellerEmail, double amount, TransactionStatus status) {
        this.groupBuyId = groupBuyId;
        this.escrowTransactionId = escrowTransactionId;
        this.transactionType = transactionType;
        this.currency = currency;
        this.itemName = itemName;
        this.buyerEmail = buyerEmail;
        this.sellerEmail = sellerEmail;
        this.amount = amount;
        this.status = status;
    }

    @PrePersist
    public void prePersist() {
        createdAt = OffsetDateTime.now();
        updatedAt = OffsetDateTime.now();
    }

    @PreUpdate
    public void preUpdate() {
        updatedAt = OffsetDateTime.now();
    }

}
