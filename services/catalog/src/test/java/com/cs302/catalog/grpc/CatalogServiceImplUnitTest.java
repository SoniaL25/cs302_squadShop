package com.cs302.catalog.grpc;

import com.cs302.catalog.model.Product;
import com.cs302.catalog.repository.ProductRepository;
import io.grpc.stub.StreamObserver;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.*;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;

public class CatalogServiceImplUnitTest {

    @Mock
    private ProductRepository productRepository;

    @InjectMocks
    private CatalogServiceImpl catalogService;

    @Captor
    private ArgumentCaptor<ProductResponse> productResponseCaptor;

    @BeforeEach
    void setup() {
        MockitoAnnotations.openMocks(this);
    }

    @Test
    void testGetProductFound() {
        Product product = new Product(1L, "Laptop", "Gaming laptop", 1500.0, 10);
        when(productRepository.findById(1L)).thenReturn(Optional.of(product));

        StreamObserver<ProductResponse> observer = mock(StreamObserver.class);
        ProductRequest request = ProductRequest.newBuilder()
                .setProductId("1")
                .build();

        catalogService.getProduct(request, observer);

        verify(observer).onNext(productResponseCaptor.capture());
        ProductResponse response = productResponseCaptor.getValue();

        assertEquals("Laptop", response.getName());
        assertEquals(1500.0, response.getPrice());
        assertEquals("1", response.getProductId());
        verify(observer).onCompleted();
    }

    @Test
    void testGetProductNotFound() {
        when(productRepository.findById(2L)).thenReturn(Optional.empty());

        StreamObserver<ProductResponse> observer = mock(StreamObserver.class);
        ProductRequest request = ProductRequest.newBuilder()
                .setProductId("2") 
                .build();

        catalogService.getProduct(request, observer);

        verify(observer).onNext(productResponseCaptor.capture());
        ProductResponse response = productResponseCaptor.getValue();

        assertEquals("Not found", response.getName());
        assertEquals(0.0, response.getPrice());
        assertEquals("2", response.getProductId());
    }

    @Test
    void testInvalidIdFormat() {
        StreamObserver<ProductResponse> observer = mock(StreamObserver.class);
        ProductRequest request = ProductRequest.newBuilder()
                .setProductId("abc") 
                .build();

        catalogService.getProduct(request, observer);

        verify(observer).onNext(productResponseCaptor.capture());
        ProductResponse response = productResponseCaptor.getValue();

        assertEquals("Invalid ID format", response.getName());
        assertEquals("abc", response.getProductId());
        verify(observer).onCompleted();
    }
}