package com.gb.payment.repo;

import com.gb.payment.model.PaymentTransaction;
import com.gb.payment.enums.TransactionStatus;
import com.gb.payment.enums.TransactionType;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.test.context.TestPropertySource;
import java.util.List;
import static org.assertj.core.api.Assertions.assertThat;

@Tag("unit")
@DataJpaTest
@TestPropertySource(locations = "classpath:application-test.properties")
public class PaymentTransactionRepositoryTest {

    @Autowired
    public PaymentTransactionRepository paymentTransactionRepository;

    @Test
    @DisplayName("Test findByEscrowTransactionId")
    public void testFindByEscrowTransactionId() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByEscrowTransactionId method
        PaymentTransaction found = paymentTransactionRepository.findByEscrowTransactionId("ESP123456");
        assertThat(found).isNotNull();
        assertThat(found.getEscrowTransactionId()).isEqualTo("ESP123456");
        assertThat(found.getGroupBuyId()).isEqualTo(0000015346L);
        assertThat(found.getAmount()).isEqualTo(25.50);
        assertThat(found.getStatus()).isEqualTo(TransactionStatus.PAID);
    }

    @Test
    @DisplayName("Test findByStatus")
    public void testFindByStatus() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByStatus method
        List<PaymentTransaction> foundPayments = paymentTransactionRepository.findByStatus(TransactionStatus.PAID);
        assertThat(foundPayments).hasSize(1);
        assertThat(foundPayments.get(0).getStatus()).isEqualTo(TransactionStatus.PAID);
    }

    @Test
    @DisplayName("Test findByTransactionType")
    public void testFindByTransactionType() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByTransactionType method
        List<PaymentTransaction> foundPayments = paymentTransactionRepository.findByTransactionType(TransactionType.DEPOSIT);
        assertThat(foundPayments).hasSize(1);
        assertThat(foundPayments.get(0).getTransactionType()).isEqualTo(TransactionType.DEPOSIT);
    }

    @Test
    @DisplayName("Test findByBuyerEmail")
    public void testFindByBuyerEmail() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByEscrowTransactionId method
        List<PaymentTransaction> foundPayments = paymentTransactionRepository.findByBuyerEmail("buyer@email.com");
        assertThat(foundPayments).hasSize(1);
        assertThat(foundPayments.get(0).getBuyerEmail().equals("buyer@email.com"));
    }

    @Test
    @DisplayName("Test findByGroupBuyIdAndStatus")
    public void testFindByGroupBuyIdAndStatus() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByGroupBuyIdAndStatus method
        List<PaymentTransaction> foundPayments = paymentTransactionRepository.findByGroupBuyIdAndStatus(0000015346L, TransactionStatus.PAID);
        assertThat(foundPayments).hasSize(1);
        assertThat(foundPayments.get(0).getGroupBuyId().equals(0000015346L));
        assertThat(foundPayments.get(0).getStatus().equals(TransactionStatus.PAID));
    }

    @Test
    @DisplayName("Test findByGroupBuyIdWithBuyerEmailAndTransactionType")
    public void testFindByGroupBuyIdWithBuyerEmailAndTransactionType() {
        PaymentTransaction paymentTransaction = new PaymentTransaction();
        paymentTransaction.setGroupBuyId(0000015346L);
        paymentTransaction.setEscrowTransactionId("ESP123456");
        paymentTransaction.setTransactionType(TransactionType.DEPOSIT);
        paymentTransaction.setCurrency("SGD");
        paymentTransaction.setBuyerEmail("buyer@email.com");
        paymentTransaction.setSellerEmail("seller@email.com");
        paymentTransaction.setAmount(25.50);
        paymentTransaction.setStatus(TransactionStatus.PAID);
        paymentTransactionRepository.save(paymentTransaction);

        // Test the findByGroupBuyIdAndBuyerEmail method
        PaymentTransaction found = paymentTransactionRepository.findByGroupBuyIdAndBuyerEmailAndTransactionType(0000015346L, "buyer@email.com", TransactionType.DEPOSIT);
        assertThat(found).isNotNull();
        assertThat(found.getGroupBuyId().equals(0000015346L));
        assertThat(found.getBuyerEmail().equals("buyer@email.com"));
        assertThat(found.getTransactionType().equals(TransactionType.DEPOSIT));
    }
}
