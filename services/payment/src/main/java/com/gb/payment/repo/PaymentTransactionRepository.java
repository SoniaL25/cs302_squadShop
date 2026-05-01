package com.gb.payment.repo;

import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.model.PaymentTransaction;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.List;

@Repository
public interface PaymentTransactionRepository extends JpaRepository<PaymentTransaction, Long> {

    // find payment transaction by escrow transaction id
    PaymentTransaction findByEscrowTransactionId(String escrowTransactionId);

    // find payment transaction by status
    List<PaymentTransaction> findByStatus(TransactionStatus status);

    // find payment transaction by type
    List<PaymentTransaction> findByTransactionType(TransactionType transactionType);

    // find payment transaction by buyer email
    List<PaymentTransaction> findByBuyerEmail(String buyerEmail);

    // find payment transaction by group buy ID
    List<PaymentTransaction> findByGroupBuyId(Long id);

    // find payment transaction by group buy ID and status
    List<PaymentTransaction> findByGroupBuyIdAndStatus(Long id, TransactionStatus status);

    // find payment transaction by group buy ID and buyer email
    List<PaymentTransaction> findByGroupBuyIdAndBuyerEmail(Long id, String buyerEmail);

    // find payment transaction by group buy ID, buyer email and transaction
    PaymentTransaction findByGroupBuyIdAndBuyerEmailAndTransactionType(Long id, String buyerEmail, TransactionType transactionType);
}


