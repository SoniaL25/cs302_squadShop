package com.gb.payment.service.escrow;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.gb.payment.dto.PaymentLinkDTO;
import com.gb.payment.dto.PaymentRequestDTO;
import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.grpc.Address;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import reactor.core.publisher.Mono;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class EscrowServiceTest {

    @Mock
    private EscrowClient escrow;
    @Mock
    private EscrowRequestBuilder builder;

    @InjectMocks
    private EscrowService escrowService;

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Test
    void getPaymentLink_ShouldReturnPaymentLinkDTO() throws Exception {
        PaymentRequestDTO mockRequest = mock(PaymentRequestDTO.class);
        when(builder.buildPaymentRequestDTO(any(), anyLong(), anyString(), anyString(), anyString(), anyString(), anyDouble(), any()))
                .thenReturn(mockRequest);

        JsonNode mockResponse = objectMapper.readTree("{\"landing_page\":\"http://payment.url\",\"transaction_id\":\"txn123\"}");
        when(escrow.getEscrowPayLink(mockRequest)).thenReturn(Mono.just(mockResponse));

        Address address = Address.newBuilder().setLine1("test").setCity("test").setState("test").setCountry("SG").setPostCode("123456").build();
        PaymentLinkDTO result = escrowService.getPaymentLink(TransactionType.DEPOSIT, "buyer@test.com", "seller@test.com", 1L, 100.0, "Test Item", address, "usd");

        assertEquals("http://payment.url", result.getLink());
        assertEquals("txn123", result.getTransactionId());
    }

    @Test
    void refundTransaction_ShouldReturnTrue() {
        when(escrow.setTransactionStatus(anyString(), anyString(), any())).thenReturn(Mono.just(createMockJsonNode()));

        boolean result = escrowService.refundTransaction("txn123", "buyer@test.com", "seller@test.com");

        assertTrue(result);
    }

    @Test
    void releasePaymentToSeller_ShouldReturnTrue() {
        JsonNode mockTxnResponse = createMockTransactionResponseWithDisbursementSet();
        when(escrow.getTransaction("txn123")).thenReturn(Mono.just(mockTxnResponse));
        when(escrow.setTransactionStatus(anyString(), anyString(), any())).thenReturn(Mono.just(createMockJsonNode()));

        boolean result = escrowService.releasePaymentToSeller("txn123", "buyer@test.com", "seller@test.com");

        assertTrue(result);
    }

    @Test
    void getTransaction_ShouldReturnJsonNode() {
        JsonNode mockResponse = createMockJsonNode();
        when(escrow.getTransaction("txn123")).thenReturn(Mono.just(mockResponse));

        JsonNode result = escrowService.getTransaction("txn123");

        assertEquals(mockResponse, result);
    }

    @Test
    void approvalPayment_ShouldReturnJsonNode() {
        JsonNode mockTxnResponse = createMockTransactionResponse();
        JsonNode mockApprovalResponse = createMockJsonNode();
        when(escrow.getTransaction("txn123")).thenReturn(Mono.just(mockTxnResponse));
        when(escrow.getSellerDisbusementMethods(anyString(), anyString())).thenReturn(Mono.just(createMockDisbursementResponse()));
        when(escrow.setSellerDisbusementMethods(anyString(), anyString(), anyString())).thenReturn(Mono.just(createMockSetDisbursementResponse()));
        when(escrow.approvePayment("txn123", 100.0)).thenReturn(Mono.just(mockApprovalResponse));

        JsonNode result = escrowService.approvalPayment("txn123", 100.0, "seller@test.com");

        assertEquals(mockApprovalResponse, result);
    }

    private JsonNode createMockJsonNode() {
        try {
            return objectMapper.readTree("{\"items\":[{\"status\":{\"shipped\":true,\"received\":true,\"accepted\":true,\"rejected\":true,\"shipped_returned\":true,\"received_returned\":true,\"accepted_returned\":true}}]}");
        } catch (Exception e) {
            return objectMapper.createObjectNode();
        }
    }

    private JsonNode createMockTransactionResponse() {
        try {
            return objectMapper.readTree("{\"parties\":[{\"role\":\"seller\",\"disbursement_method_selected\":false}]}");
        } catch (Exception e) {
            return objectMapper.createObjectNode();
        }
    }

    private JsonNode createMockTransactionResponseWithDisbursementSet() {
        try {
            return objectMapper.readTree("{\"parties\":[{\"role\":\"seller\",\"disbursement_method_selected\":true}]}");
        } catch (Exception e) {
            return objectMapper.createObjectNode();
        }
    }

    private JsonNode createMockDisbursementResponse() {
        try {
            return objectMapper.readTree("{\"saved_disbursement_methods\":[{\"type\":\"wire_transfer\",\"id\":\"wire123\"}]}");
        } catch (Exception e) {
            return objectMapper.createObjectNode();
        }
    }

    private JsonNode createMockSetDisbursementResponse() {
        try {
            return objectMapper.readTree("{\"selected_disbursement_method\":{\"id\":\"wire123\"}}");
        } catch (Exception e) {
            return objectMapper.createObjectNode();
        }
    }
}