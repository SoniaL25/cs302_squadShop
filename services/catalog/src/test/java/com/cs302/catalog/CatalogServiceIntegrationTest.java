package com.cs302.catalog;

import java.io.IOException;

import org.junit.jupiter.api.AfterEach;
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import com.cs302.catalog.grpc.CatalogServiceGrpc;
import com.cs302.catalog.grpc.CatalogServiceImpl;
import com.cs302.catalog.grpc.ProductList;
import com.cs302.catalog.grpc.ProductRequest;
import com.cs302.catalog.grpc.ProductResponse;
import com.cs302.catalog.model.Product;
import com.cs302.catalog.repository.ProductRepository;
import com.google.protobuf.Empty;

import io.grpc.ManagedChannel;
import io.grpc.Server;
import io.grpc.inprocess.InProcessChannelBuilder;
import io.grpc.inprocess.InProcessServerBuilder;

@SpringBootTest
@ActiveProfiles("test") // ensure you’re not using docker Postgres env
public class CatalogServiceIntegrationTest {

    private static Server grpcServer;
    private static ManagedChannel channel;
    private static CatalogServiceGrpc.CatalogServiceBlockingStub stub;

    @Autowired
    private ProductRepository productRepository;

    @BeforeEach
    void startServer(@Autowired CatalogServiceImpl catalogService) throws IOException {
        // Start an in-process gRPC server using your real CatalogServiceImpl bean
        String serverName = InProcessServerBuilder.generateName();
        grpcServer = InProcessServerBuilder.forName(serverName)
                .directExecutor()
                .addService(catalogService)
                .build()
                .start();

        channel = InProcessChannelBuilder.forName(serverName)
                .directExecutor()
                .build();

        stub = CatalogServiceGrpc.newBlockingStub(channel);
    }

    @AfterEach
    void shutdown() throws InterruptedException {
        if (channel != null) channel.shutdownNow();
        if (grpcServer != null) grpcServer.shutdownNow();
    }

    @Test
    void testListProductsAndGetProduct() {
        // Arrange - seed test data
        productRepository.deleteAll();
        Product apple = new Product(null, "Apple", "Red apple", 1.99, 50);
        Product banana = new Product(null, "Banana", "Yellow banana", 0.99, 100);
        productRepository.save(apple);
        productRepository.save(banana);

        // Act - call gRPC listProducts
        ProductList responseList = stub.listProducts(Empty.newBuilder().build());
        assertEquals(2, responseList.getProductsCount(), "Should return 2 products");

        // Act - call gRPC getProduct for one product
        ProductRequest req = ProductRequest.newBuilder()
                .setProductId(String.valueOf(apple.getId())) // ✅ changed
                .build();
        ProductResponse resp = stub.getProduct(req);

        // Assert - check correct data returned
        assertEquals("Apple", resp.getName());
        assertEquals(1.99, resp.getPrice());
        assertEquals(50, resp.getStock());
        assertEquals(String.valueOf(apple.getId()), resp.getProductId());
    }
}