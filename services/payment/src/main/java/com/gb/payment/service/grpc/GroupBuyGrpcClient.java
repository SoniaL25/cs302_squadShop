package com.gb.payment.service.grpc;

import groupbuy.GroupBuyServiceGrpc;
import groupbuy.GroupBuyProto;
import io.grpc.StatusRuntimeException;
import lombok.AllArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

@Service
@Slf4j
@AllArgsConstructor
public class GroupBuyGrpcClient {

    private final GroupBuyServiceGrpc.GroupBuyServiceBlockingStub groupBuyStub;

    public boolean sendPaymentCallback(String buyerEmail, long groupBuyId, String paymentStatus) {

        // Build request using nested class
        GroupBuyProto.PaymentCallbackRequest request = GroupBuyProto.PaymentCallbackRequest.newBuilder()
                .setBuyerEmail(buyerEmail)
                .setGroupBuyId(groupBuyId)
                .setPaymentStatus(paymentStatus)
                .build();

        log.info("[GroupBuy GRPC] Sending payment callback request: {}", request);

        try {
            // Call gRPC service
            GroupBuyProto.PaymentCallbackResponse response = groupBuyStub.paymentCallback(request);
            log.info("[GroupBuy GRPC] Grpbuy {} Callback response: '{}'", response.getGroupId(), response.getMessage());
            return response.getSuccess();
        } catch (StatusRuntimeException e) {
            log.error("[GroupBuy GRPC] gRPC call failed for request {}: status={}", request, e.getStatus(), e);
            return false;
        } catch (Exception e) {
            log.error("[GroupBuy GRPC] Unexpected error sending payment callback for request {}", request, e);
            return false;
        }
    }
}