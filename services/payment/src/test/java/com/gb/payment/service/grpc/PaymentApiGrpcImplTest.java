package com.gb.payment.service.grpc;

import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.PaymentService;
import io.grpc.stub.StreamObserver;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;
import org.junit.jupiter.api.Tag;

@Tag("unit")
@ExtendWith(MockitoExtension.class)
class PaymentApiGrpcImplTest {

    @Mock
    private PaymentService paymentService;

    @Mock
    private StreamObserver<HealthStatusResponse> healthResponseObserver;

    @Mock
    private StreamObserver<PaymentLinkResponse> paymentLinkResponseObserver;

    @Mock
    private StreamObserver<RefundStatusResponse> refundResponseObserver;

    @Mock
    private StreamObserver<UpdateGroupBuyIdResponse> updateResponseObserver;

    @Mock
    private StreamObserver<ReleasePaymentResponse> releaseResponseObserver;

    private PaymentApiGrpcImpl grpcService;

    @BeforeEach
    void setUp() {
        grpcService = new PaymentApiGrpcImpl(paymentService);
    }

    @Test
    void healthCheck_ReturnsHealthyStatus() {
        EmptyRequest request = EmptyRequest.newBuilder().build();

        grpcService.healthCheck(request, healthResponseObserver);

        ArgumentCaptor<HealthStatusResponse> responseCaptor = ArgumentCaptor.forClass(HealthStatusResponse.class);
        verify(healthResponseObserver).onNext(responseCaptor.capture());
        verify(healthResponseObserver).onCompleted();

        HealthStatusResponse response = responseCaptor.getValue();
        assertThat(response.getStatus()).isEqualTo(200);
        assertThat(response.getMessage()).isEqualTo("Server is Healthy!");
    }

    @Test
    void getPaymentLink_Success_ReturnsPaymentUrl() {
        Address address = Address.newBuilder()
                .setLine1("123 Test St")
                .setCity("Test City")
                .setState("Test State")
                .setPostCode("12345")
                .setCountry("Test Country")
                .build();

        PaymentLinkRequest request = PaymentLinkRequest.newBuilder()
                .setBuyerEmail("buyer@test.com")
                .setSellerEmail("seller@test.com")
                .setGroupBuyId(123L)
                .setTotalPrice(100.0)
                .setItemTitle("Test Item")
                .setAddress(address)
                .setTransType("DEPOSIT")
                .build();

        when(paymentService.getPaymentLink(
                eq(TransactionType.DEPOSIT),
                eq("buyer@test.com"),
                eq("seller@test.com"),
                eq(123L),
                eq(100.0),
                eq("Test Item"),
                eq(address)
        )).thenReturn("http://payment.link");

        grpcService.getPaymentLink(request, paymentLinkResponseObserver);

        ArgumentCaptor<PaymentLinkResponse> responseCaptor = ArgumentCaptor.forClass(PaymentLinkResponse.class);
        verify(paymentLinkResponseObserver).onNext(responseCaptor.capture());
        verify(paymentLinkResponseObserver).onCompleted();

        PaymentLinkResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isTrue();
        assertThat(response.getMessage()).isEqualTo("Deposit created successfully");
        assertThat(response.getPaymentLink()).isEqualTo("http://payment.link");
    }

    @Test
    void getPaymentLink_ServiceThrowsException_ReturnsErrorResponse() {
        PaymentLinkRequest request = PaymentLinkRequest.newBuilder()
                .setBuyerEmail("buyer@test.com")
                .setTransType("DEPOSIT")
                .build();

        when(paymentService.getPaymentLink(any(TransactionType.class), anyString(), anyString(), 
                anyLong(), anyDouble(), anyString(), any(Address.class)))
                .thenThrow(new RuntimeException("Service error"));

        grpcService.getPaymentLink(request, paymentLinkResponseObserver);

        ArgumentCaptor<PaymentLinkResponse> responseCaptor = ArgumentCaptor.forClass(PaymentLinkResponse.class);
        verify(paymentLinkResponseObserver).onNext(responseCaptor.capture());
        verify(paymentLinkResponseObserver).onCompleted();

        PaymentLinkResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isFalse();
        assertThat(response.getMessage()).contains("Failed to getting payment link: Service error");
        assertThat(response.getPaymentLink()).isEmpty();
    }

    @Test
    void refundPayment_Success_ReturnsSuccessResponse() {
        RefundRequest request = RefundRequest.newBuilder()
                .setGroupBuyId(123L)
                .setTransType("DEPOSIT")
                .addAllBuyerEmail(List.of("buyer1@test.com", "buyer2@test.com"))
                .build();

        when(paymentService.refundToBuyers(eq(TransactionType.DEPOSIT), eq(123L), eq(List.of("buyer1@test.com", "buyer2@test.com"))))
                .thenReturn(true);

        grpcService.refundPayment(request, refundResponseObserver);

        ArgumentCaptor<RefundStatusResponse> responseCaptor = ArgumentCaptor.forClass(RefundStatusResponse.class);
        verify(refundResponseObserver).onNext(responseCaptor.capture());
        verify(refundResponseObserver).onCompleted();

        RefundStatusResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isTrue();
        assertThat(response.getMessage()).isEqualTo("Deposit refunded successfully");
    }

    @Test
    void refundPayment_ServiceThrowsException_ReturnsErrorResponse() {
        RefundRequest request = RefundRequest.newBuilder()
                .setGroupBuyId(123L)
                .setTransType("DEPOSIT")
                .build();

        when(paymentService.refundToBuyers(any(TransactionType.class), anyLong(), anyList()))
                .thenThrow(new RuntimeException("Refund failed"));

        grpcService.refundPayment(request, refundResponseObserver);

        ArgumentCaptor<RefundStatusResponse> responseCaptor = ArgumentCaptor.forClass(RefundStatusResponse.class);
        verify(refundResponseObserver).onNext(responseCaptor.capture());
        verify(refundResponseObserver).onCompleted();

        RefundStatusResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isFalse();
        assertThat(response.getMessage()).contains("Failed to process full refund: Refund failed");
    }

    @Test
    void updateGroupBuyId_Success_ReturnsSuccessResponse() {
        UpdateGroupBuyIdRequest request = UpdateGroupBuyIdRequest.newBuilder()
                .setOldGroupBuyId(123L)
                .setNewGroupBuyId(456L)
                .build();

        when(paymentService.updateGroupBuyId(123L, 456L)).thenReturn(true);

        grpcService.updateGroupBuyId(request, updateResponseObserver);

        ArgumentCaptor<UpdateGroupBuyIdResponse> responseCaptor = ArgumentCaptor.forClass(UpdateGroupBuyIdResponse.class);
        verify(updateResponseObserver).onNext(responseCaptor.capture());
        verify(updateResponseObserver).onCompleted();

        UpdateGroupBuyIdResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isTrue();
        assertThat(response.getMessage()).isEqualTo("Group buy Id changed successfully");
    }

    @Test
    void updateGroupBuyId_ServiceReturnsFalse_ReturnsFailureResponse() {
        UpdateGroupBuyIdRequest request = UpdateGroupBuyIdRequest.newBuilder()
                .setOldGroupBuyId(123L)
                .setNewGroupBuyId(456L)
                .build();

        when(paymentService.updateGroupBuyId(123L, 456L)).thenReturn(false);

        grpcService.updateGroupBuyId(request, updateResponseObserver);

        ArgumentCaptor<UpdateGroupBuyIdResponse> responseCaptor = ArgumentCaptor.forClass(UpdateGroupBuyIdResponse.class);
        verify(updateResponseObserver).onNext(responseCaptor.capture());
        verify(updateResponseObserver).onCompleted();

        UpdateGroupBuyIdResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isFalse();
        assertThat(response.getMessage()).isEqualTo("Group buy Id change failed");
    }

    @Test
    void updateGroupBuyId_ServiceThrowsException_ReturnsErrorResponse() {
        UpdateGroupBuyIdRequest request = UpdateGroupBuyIdRequest.newBuilder()
                .setOldGroupBuyId(123L)
                .setNewGroupBuyId(456L)
                .build();

        when(paymentService.updateGroupBuyId(anyLong(), anyLong()))
                .thenThrow(new RuntimeException("Update failed"));

        grpcService.updateGroupBuyId(request, updateResponseObserver);

        ArgumentCaptor<UpdateGroupBuyIdResponse> responseCaptor = ArgumentCaptor.forClass(UpdateGroupBuyIdResponse.class);
        verify(updateResponseObserver).onNext(responseCaptor.capture());
        verify(updateResponseObserver).onCompleted();

        UpdateGroupBuyIdResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isFalse();
        assertThat(response.getMessage()).contains("Failed to process group buy id change: Update failed");
    }

    @Test
    void releasePayment_Success_ReturnsSuccessResponse() {
        ReleasePaymentRequest request = ReleasePaymentRequest.newBuilder()
                .setGroupBuyId(123L)
                .build();

        when(paymentService.releaseToSeller(123L)).thenReturn(true);

        grpcService.releasePayment(request, releaseResponseObserver);

        ArgumentCaptor<ReleasePaymentResponse> responseCaptor = ArgumentCaptor.forClass(ReleasePaymentResponse.class);
        verify(releaseResponseObserver).onNext(responseCaptor.capture());
        verify(releaseResponseObserver).onCompleted();

        ReleasePaymentResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isTrue();
        assertThat(response.getMessage()).isEqualTo("Payment released successfully");
    }

    @Test
    void releasePayment_ServiceThrowsException_ReturnsErrorResponse() {
        ReleasePaymentRequest request = ReleasePaymentRequest.newBuilder()
                .setGroupBuyId(123L)
                .build();

        when(paymentService.releaseToSeller(anyLong()))
                .thenThrow(new RuntimeException("Release failed"));

        grpcService.releasePayment(request, releaseResponseObserver);

        ArgumentCaptor<ReleasePaymentResponse> responseCaptor = ArgumentCaptor.forClass(ReleasePaymentResponse.class);
        verify(releaseResponseObserver).onNext(responseCaptor.capture());
        verify(releaseResponseObserver).onCompleted();

        ReleasePaymentResponse response = responseCaptor.getValue();
        assertThat(response.getSuccess()).isFalse();
        assertThat(response.getMessage()).contains("Failed to process payment release: Release failed");
    }
}