package com.gb.payment.service.escrow;

import org.junit.jupiter.api.Tag;
import com.gb.payment.config.EscrowProperties;
import com.gb.payment.dto.PaymentRequestDTO;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.grpc.Address;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import java.util.List;
import static org.assertj.core.api.Assertions.assertThat;

@Tag("unit")
class EscrowRequestBuilderTest {

    private EscrowRequestBuilder requestBuilder;

    @BeforeEach
    void setUp() {
        // Mock EscrowProperties
        EscrowProperties props = new EscrowProperties();
        props.setEmail("broker@email.com");

        requestBuilder = new EscrowRequestBuilder(props);
    }

    @Test
    void testBuildPayTransactionRequest_ForDeposit() {
        // Arrange
        Address addr = Address.newBuilder()
                .setLine1("123 Street")
                .setCity("Singapore")
                .setState("SG")
                .setCountry("SG")
                .setPostCode("123456")
                .build();
        Long groupId = 999L;

        // Act
        PaymentRequestDTO request = requestBuilder.buildPaymentRequestDTO(
                TransactionType.DEPOSIT,
                groupId,
                "buyer@email.com",
                "seller@email.com",
                "SGD",
                "F1 Cap",
                100.0,
                addr
        );

        // Assert
        assertThat(request).isNotNull();
        assertThat(request.getCurrency()).isEqualTo("SGD");
        assertThat(request.getDescription()).contains("DEPOSIT for group buy 999");
        assertThat(request.getParties()).hasSize(3);

        List<PaymentRequestDTO.Party> parties = request.getParties();
        assertThat(parties)
                .anyMatch(p -> p.role().equals("buyer") && p.customer().equals("buyer@email.com"))
                .anyMatch(p -> p.role().equals("seller") && p.customer().equals("seller@email.com"))
                .anyMatch(p -> p.role().equals("broker") && p.customer().equals("broker@email.com"));

        // Deposit should create 1 item
        assertThat(request.getItems()).hasSize(1);
        assertThat(request.getItems().get(0).description()).contains("DEPOSIT for group buy 999");
        assertThat(request.getItems().get(0).schedule().get(0).amount()).isEqualTo(100.0);
    }

    @Test
    void testBuildPayTransactionRequest_ForFullPayment() {
        // Arrange
        Address addr = Address.newBuilder()
                .setLine1("456 Road")
                .setCity("Singapore")
                .setState("SG")
                .setCountry("SG")
                .setPostCode("654321")
                .build();

        // Act
        PaymentRequestDTO request = requestBuilder.buildPaymentRequestDTO(
                TransactionType.FULL,
                1000L,
                "buyer@email.com",
                "seller@email.com",
                "USD",
                "Keyboard",
                200.0,
                addr
        );

        // Assert
        assertThat(request.getItems()).hasSize(1);
        assertThat(request.getItems().get(0).description()).contains("FULL for group buy 1000");
        assertThat(request.getItems().get(0).schedule().get(0).amount()).isEqualTo(200.0);
    }

    @Test
    void testBuildAddressIncludedInBuyer() {
        // Act
        PaymentRequestDTO req = requestBuilder.buildPaymentRequestDTO(
                TransactionType.DEPOSIT,
                1L,
                "buyer@a.com",
                "seller@b.com",
                "SGD",
                "Item",
                10.0,
                Address.newBuilder()
                        .setLine1("Blk 123")
                        .setCity("SG")
                        .setState("SG")
                        .setCountry("SG")
                        .setPostCode("888888")
                        .build()
        );

        PaymentRequestDTO.Party buyer = req.getParties().stream()
                .filter(p -> p.role().equals("buyer"))
                .findFirst()
                .orElseThrow();

        PaymentRequestDTO.EscrowAddress result = buyer.address();

        // Assert
        assertThat(result).isNotNull();
        assertThat(result.city()).isEqualTo("SG");
        assertThat(result.country()).isEqualTo("SG");
        assertThat(result.postCode()).isEqualTo("888888");
    }
}