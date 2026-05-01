package com.gb.payment.service.grpc;

import groupbuy.GroupBuyServiceGrpc;
import groupbuy.GroupBuyProto.PaymentCallbackRequest;
import groupbuy.GroupBuyProto.PaymentCallbackResponse;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class GroupBuyGrpcClientTest {

    @Mock
    private GroupBuyServiceGrpc.GroupBuyServiceBlockingStub groupBuyStub;

    @InjectMocks
    private GroupBuyGrpcClient grpcClient;

    @Test
    void sendPaymentCallback_ShouldReturnSuccess() {
        PaymentCallbackResponse mockResponse = PaymentCallbackResponse.newBuilder()
                .setSuccess(true)
                .setMessage("Success")
                .build();
        when(groupBuyStub.paymentCallback(any(PaymentCallbackRequest.class))).thenReturn(mockResponse);

        boolean result = grpcClient.sendPaymentCallback("buyer@test.com", 1L, "DEPOSIT_PAID");

        assertTrue(result);
        verify(groupBuyStub).paymentCallback(any(PaymentCallbackRequest.class));
    }

    @Test
    void sendPaymentCallback_ShouldReturnFailure() {
        PaymentCallbackResponse mockResponse = PaymentCallbackResponse.newBuilder()
                .setSuccess(false)
                .setMessage("Failed")
                .build();
        when(groupBuyStub.paymentCallback(any(PaymentCallbackRequest.class))).thenReturn(mockResponse);

        boolean result = grpcClient.sendPaymentCallback("buyer@test.com", 1L, "DEPOSIT_FAILED");

        assertFalse(result);
        verify(groupBuyStub).paymentCallback(any(PaymentCallbackRequest.class));
    }
}