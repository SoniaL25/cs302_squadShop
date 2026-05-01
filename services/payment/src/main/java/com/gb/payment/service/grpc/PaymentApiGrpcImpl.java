package com.gb.payment.service.grpc;

import com.gb.payment.enums.TransactionType;
import com.gb.payment.service.PaymentService;
import io.grpc.stub.StreamObserver;
import lombok.AllArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import net.devh.boot.grpc.server.service.GrpcService;

@Slf4j
@AllArgsConstructor
@GrpcService
public class PaymentApiGrpcImpl extends PaymentApiServiceGrpc.PaymentApiServiceImplBase {

	// Only inject the business logic service
	private final PaymentService paymentService;

	@Override
	public void healthCheck(EmptyRequest emptyRequest, StreamObserver<HealthStatusResponse> responseObserver) {

		// Build response
		HealthStatusResponse response = HealthStatusResponse.newBuilder()
				.setStatus(200)
				.setMessage("Server is Healthy!")
				.build();

		// Send response
		responseObserver.onNext(response);
		responseObserver.onCompleted();
	}

	@Override
	public void getPaymentLink(PaymentLinkRequest request,
			StreamObserver<PaymentLinkResponse> responseObserver) {
		try {
			log.info("[Payment GRPC] Getting payment link for buyer {} in group buy {}",
					request.getBuyerEmail(), request.getGroupBuyId());

			// Get transaction type
			TransactionType txnType = TransactionType.valueOf(request.getTransType().toUpperCase());

			// Delegate to service layer
			String paymentUrl = paymentService.getPaymentLink(
					txnType,
					request.getBuyerEmail(),
					request.getSellerEmail(),
					request.getGroupBuyId(),
					request.getTotalPrice(),
					request.getItemTitle(),
					request.getAddress());

			// Build response
			PaymentLinkResponse response = PaymentLinkResponse.newBuilder()
					.setSuccess(true)
					.setMessage("Deposit created successfully")
					.setPaymentLink(paymentUrl)
					.build();

			// Send response
			responseObserver.onNext(response);
			responseObserver.onCompleted();

		} catch (Exception e) {
			log.error("[Payment GRPC] Error in getting payment link - ", e);

			PaymentLinkResponse response = PaymentLinkResponse.newBuilder()
					.setSuccess(false)
					.setMessage("Failed to getting payment link: " + e.getMessage())
					.setPaymentLink("")
					.build();

			responseObserver.onNext(response);
			responseObserver.onCompleted();
		}
	}

	@Override
	public void refundPayment(RefundRequest request,
			StreamObserver<RefundStatusResponse> responseObserver) {
		try {
			log.info("[Payment GRPC] Processing deposit refund for group buy {}",
					request.getGroupBuyId());

			// Get transaction type
			TransactionType txnType = TransactionType.valueOf(request.getTransType().toUpperCase());

			// Delegate to service layer
			boolean refundSuccess = paymentService.refundToBuyers(
					txnType,
					request.getGroupBuyId(),
					request.getBuyerEmailList());

			// Build response
			RefundStatusResponse response = RefundStatusResponse.newBuilder()
					.setSuccess(refundSuccess)
					.setMessage("Deposit refunded successfully")
					.build();

			// Send response
			responseObserver.onNext(response);
			responseObserver.onCompleted();

		} catch (Exception e) {
			log.error("[Payment GRPC] Error processing full refund", e);

			RefundStatusResponse response = RefundStatusResponse.newBuilder()
					.setSuccess(false)
					.setMessage("Failed to process full refund: " + e.getMessage())
					.build();

			responseObserver.onNext(response);
			responseObserver.onCompleted();
		}
	}

	@Override
	public void updateGroupBuyId(UpdateGroupBuyIdRequest request,
			StreamObserver<UpdateGroupBuyIdResponse> responseObserver) {

		try {
			log.info("[Payment GRPC] Processing group buy id change for tempo group buy {}",
					request.getOldGroupBuyId());

			// Delegate to service layer
			boolean changeSuccess = paymentService.updateGroupBuyId(
					request.getOldGroupBuyId(),
					request.getNewGroupBuyId());

			// Build response
			UpdateGroupBuyIdResponse response;
			if (changeSuccess) {
				response = UpdateGroupBuyIdResponse.newBuilder()
						.setSuccess(changeSuccess)
						.setMessage("Group buy Id changed successfully")
						.build();
			} else {
				response = UpdateGroupBuyIdResponse.newBuilder()
						.setSuccess(changeSuccess)
						.setMessage("Group buy Id change failed")
						.build();
			}

			// Send response
			responseObserver.onNext(response);
			responseObserver.onCompleted();

		} catch (Exception e) {
			log.error("[Payment GRPC] Error processing group buy id change", e);

			UpdateGroupBuyIdResponse response = UpdateGroupBuyIdResponse.newBuilder()
					.setSuccess(false)
					.setMessage("Failed to process group buy id change: " + e.getMessage())
					.build();

			responseObserver.onNext(response);
			responseObserver.onCompleted();
		}

	}

	@Override
	public void releasePayment(ReleasePaymentRequest request,
			StreamObserver<ReleasePaymentResponse> responseObserver) {
		try {
			log.info("[Payment GRPC] Processing payment release for group buy {}",
					request.getGroupBuyId());

			// Delegate to service layer
			boolean releaseSuccess = paymentService.releaseToSeller(request.getGroupBuyId());

			// Build response
			ReleasePaymentResponse response = ReleasePaymentResponse.newBuilder()
					.setSuccess(releaseSuccess)
					.setMessage("Payment released successfully")
					.build();

			// Send response
			responseObserver.onNext(response);
			responseObserver.onCompleted();

		} catch (Exception e) {
			log.error("[Payment GRPC] Error processing payment release", e);

			ReleasePaymentResponse response = ReleasePaymentResponse.newBuilder()
					.setSuccess(false)
					.setMessage("Failed to process payment release: " + e.getMessage())
					.build();

			responseObserver.onNext(response);
			responseObserver.onCompleted();
		}
	}

}
