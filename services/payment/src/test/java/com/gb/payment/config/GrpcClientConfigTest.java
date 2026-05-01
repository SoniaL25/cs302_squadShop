package com.gb.payment.config;

import io.grpc.ManagedChannel;
import groupbuy.GroupBuyServiceGrpc;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;
import static org.junit.jupiter.api.Assertions.*;

@Tag("unit")
class GrpcClientConfigTest {

    @Test
    void grpcChannel_ShouldCreateManagedChannel() {
        GrpcClientConfig config = new GrpcClientConfig();
        ReflectionTestUtils.setField(config, "host", "localhost");
        ReflectionTestUtils.setField(config, "port", 9091);

        ManagedChannel channel = config.grpcChannel();

        assertNotNull(channel);
        assertFalse(channel.isShutdown());
        channel.shutdown();
    }

    @Test
    void yourServiceBlockingStub_ShouldCreateBlockingStub() {
        GrpcClientConfig config = new GrpcClientConfig();
        ReflectionTestUtils.setField(config, "host", "localhost");
        ReflectionTestUtils.setField(config, "port", 9091);
        
        ManagedChannel channel = config.grpcChannel();
        GroupBuyServiceGrpc.GroupBuyServiceBlockingStub stub = config.yourServiceBlockingStub(channel);

        assertNotNull(stub);
        channel.shutdown();
    }
}