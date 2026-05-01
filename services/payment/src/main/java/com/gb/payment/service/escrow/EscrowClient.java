package com.gb.payment.service.escrow;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;

import java.time.Duration;
import java.util.Map;
import java.util.function.Supplier;

import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import com.fasterxml.jackson.databind.JsonNode;
import com.gb.payment.dto.PaymentRequestDTO;
import com.gb.payment.enums.EscrowAction;
import com.gb.payment.exception.EscrowClientException;
import com.gb.payment.exception.EscrowRateLimitException;
import com.gb.payment.exception.EscrowServerException;
import com.gb.payment.service.ApiCredentialService;

import reactor.util.retry.Retry;

import lombok.extern.slf4j.Slf4j;
import reactor.core.publisher.Mono;

@Service
@Slf4j
public class EscrowClient {

	// Constants for retry logic
	private static final int MAX_RETRIES = 3;
	private static final Duration BASE_BACKOFF = Duration.ofSeconds(3);

	// Escrow WebClient
	private final WebClient client;
	private final WebClient helper;
	private final ApiCredentialService credService;

	public EscrowClient(@Qualifier("escrowClient") WebClient escrowWebClient,
			@Qualifier("integratorHelperClient") WebClient integratorHelperWebClient,
			ApiCredentialService credService) {
		this.client = escrowWebClient;
		this.helper = integratorHelperWebClient;
		this.credService = credService;
	}

	// Get Escrow Payment Landing page - POST txn details
	public Mono<JsonNode> getEscrowPayLink(PaymentRequestDTO paymentRequest) {

		return executeWithRetry(() -> handleResponse(
				client.post()
						.uri("/integration/pay/2018-03-31")
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(null))
						.bodyValue(paymentRequest),
				JsonNode.class));
	}

	// Get transaction - GET by transaction id
	public Mono<JsonNode> getTransaction(String txnId) {
		return executeWithRetry(() -> handleResponse(
				client.get()
						.uri("/2017-09-01/transaction/{id}", txnId)
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(null)),
				JsonNode.class));
	}

	// Get seller disbursement Methods - GET by transaction id and seller email
	public Mono<JsonNode> getSellerDisbusementMethods(String txnId, String sellerEmail) {
		return executeWithRetry(() -> handleResponse(
				client.get()
						.uri("/2017-09-01/transaction/{id}/disbursement_methods", txnId)
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(sellerEmail)),
				JsonNode.class));
	}

	// Set seller disbursement Methods - POST by transaction id and seller email
	public Mono<JsonNode> setSellerDisbusementMethods(String txnId, String sellerEmail, String dbmId) {

		Map<String, Object> request = Map.of("id", dbmId);

		return executeWithRetry(() -> handleResponse(
				client.post()
						.uri("/2017-09-01/transaction/{id}/disbursement_methods", txnId)
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(sellerEmail))
						// .header("As-Customer", sellerEmail)
						.bodyValue(request),
				JsonNode.class));
	}

	// Set transaction status - PATCH by transaction id and customer email
	public Mono<JsonNode> setTransactionStatus(String txnId, String custEmail, EscrowAction action) {

		log.info("[Escrow Client] Setting transaction status: txnId={}, action={}, auth={}", txnId, action,
				getAuthHeaderValue(custEmail));

		Map<String, Object> request = Map.of("action", action.getValue());
		log.info("[Escrow Client] action request: {}, action: {}", request, action.getValue());

		return executeWithRetry(() -> handleResponse(
				client.patch()
						.uri("/2017-09-01/transaction/{id}", txnId)
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(custEmail))
						.bodyValue(request),
				JsonNode.class));
	}

	// Approve Payment In
	public Mono<JsonNode> approvePayment(String txnId, double amt) {

		log.info("[Escrow Client] Approving payment: txnId={}, amt={}", txnId, String.format("%.2f", amt));
		Map<String, Object> request = Map.of("method", "credit_card", "amount", String.format("%.2f", amt));

		return executeWithRetry(() -> handleResponse(
				helper.post()
						.uri("/transaction/{id}/payments_in", txnId)
						.header(HttpHeaders.AUTHORIZATION, getAuthHeaderValue(null))
						.bodyValue(request),
				JsonNode.class));
	}

	/* ============ HELPER METHODS ============ */

	// response handler with error handling
	private <T> Mono<T> handleResponse(WebClient.RequestHeadersSpec<?> requestSpec, Class<T> responseType) {
		return requestSpec.exchangeToMono(response -> {

			log.info("[Escrow Client] Received response with status code: {}, Escrow Response: {}", response.statusCode(), response.headers().asHttpHeaders().entrySet().stream()
					.filter(entry -> !entry.getKey().startsWith("Access-Control-"))
					.toList() + "\n");
			// Check rate limit headers
			String remaining = response.headers().asHttpHeaders().getFirst("RateLimit-Remaining");
			String limit = response.headers().asHttpHeaders().getFirst("RateLimit-Limit");

			if (remaining != null && limit != null) {
				log.warn("[Escrow Client] Rate Limit: {}/{} requests remaining", remaining, limit);
			}

			// Handle 429 Too Many Requests
			if (response.statusCode() == HttpStatus.TOO_MANY_REQUESTS) {
				String retryAfter = response.headers().asHttpHeaders().getFirst("Retry-After");
				return response.bodyToMono(String.class)
						.flatMap(body -> Mono.error(new EscrowRateLimitException(retryAfter, body)));
			}

			// Handle 4xx
			if (response.statusCode().is4xxClientError()) {
				return response.bodyToMono(String.class)
						.flatMap(body -> Mono.error(new EscrowClientException("Client error: " + body)));
			}

			// Handle 5xx
			if (response.statusCode().is5xxServerError()) {
				return response.bodyToMono(String.class)
						.flatMap(body -> Mono.error(new EscrowServerException("Server error: " + body)));
			}

			// Normal successful response
			return response.bodyToMono(responseType);
		});
	}

	// retry logic for transient server errors
	private <T> Mono<T> executeWithRetry(Supplier<Mono<T>> action) {
		return Mono.defer(action)
				.retryWhen(Retry.from(companion -> companion.flatMap(signal -> {
					Throwable failure = signal.failure();

					if (failure instanceof EscrowRateLimitException) {
						EscrowRateLimitException e = (EscrowRateLimitException) failure;
						long delaySecs = e.getRetryAfterSeconds().orElse(BASE_BACKOFF.getSeconds());
						log.warn("[Escrow Client] Rate-limited, will retry after {}s (attempt {}/{}) - {}",
								delaySecs, signal.totalRetries() + 1, MAX_RETRIES, e.getMessage());
						return Mono.delay(Duration.ofSeconds(delaySecs));
					}

					if (failure instanceof EscrowServerException) {
						// simple exponential backoff
						long delaySecs = BASE_BACKOFF.getSeconds() * (long) Math.pow(2, signal.totalRetries());
						log.warn("[Escrow Client] Server error, will retry after {}s (attempt {}/{}) - {}",
								delaySecs, signal.totalRetries() + 1, MAX_RETRIES, failure.getMessage());
						return Mono.delay(Duration.ofSeconds(delaySecs));
					}

					// non-retryable => propagate immediately
					return Mono.error(failure);
				}).take(MAX_RETRIES)))
				.onErrorMap(err -> {
					// If retries exhausted and it's a server error, wrap/throw a clear
					// EscrowServerException
					if (err instanceof EscrowServerException) {
						return new EscrowServerException(
								"Escrow API failed after " + MAX_RETRIES + " retries (server error): "
										+ err.getMessage());
					}
					// otherwise propagate original
					return err;
				})
				.doOnError(e -> {
					if (e instanceof EscrowServerException) {
						log.error("[Escrow Client] Escrow API failed after {} retries (server error): {}",
								MAX_RETRIES, e.getMessage(), e);
					} else {
						log.error("[Escrow Client] Escrow API failed without retry (non-retryable error): {}",
								e.getMessage(), e);
					}
				});
	}

	// Get appropriate Auth header value
	private String getAuthHeaderValue(String email) {
		if (email == null || email.isEmpty()) {
			return credService.getBrokerAuthHeaderValue();
		}
		return credService.getCustomAuthHeaderValue(email);
	}
}
