package com.gb.payment.config;

import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import groupbuy.GroupBuyServiceGrpc;
import lombok.extern.slf4j.Slf4j;

@Configuration
@Slf4j
public class GrpcClientConfig {

    @Value("${grpc.groupbuy.host}")
    private String host;

    @Value("${grpc.groupbuy.port}")
    private int port;

    @Bean
    public ManagedChannel grpcChannel() {
        log.info("Connecting to GroupBuy gRPC server channel at {}:{}", host, port);

        return ManagedChannelBuilder
                .forAddress(host, port) // replace with your gRPC service host:port
                .usePlaintext() // remove if using TLS
                .build();
    }

    @Bean
    public GroupBuyServiceGrpc.GroupBuyServiceBlockingStub yourServiceBlockingStub(ManagedChannel channel) {
        log.info("Connecting to GroupBuy gRPC server blocking stub at {}:{}", host, port);
        return GroupBuyServiceGrpc.newBlockingStub(channel);
    }
}