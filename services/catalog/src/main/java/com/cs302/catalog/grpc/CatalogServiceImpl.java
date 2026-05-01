package com.cs302.catalog.grpc;

import java.util.Optional;

import org.lognet.springboot.grpc.GRpcService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;

import com.cs302.catalog.model.Product;
import com.cs302.catalog.repository.ProductRepository;

import io.grpc.protobuf.services.ProtoReflectionService;
import io.grpc.stub.StreamObserver;
import jakarta.transaction.Transactional;

@GRpcService
public class CatalogServiceImpl extends CatalogServiceGrpc.CatalogServiceImplBase {

    @Autowired
    private ProductRepository productRepository;

    // ---------------------------------------------------------------------
    // 1. Get a Single Product by productId
    // ---------------------------------------------------------------------
    @Override
    public void getProduct(ProductRequest request, StreamObserver<ProductResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(ProductResponse.newBuilder()
                    .setProductId(request.getProductId()) // ✅ changed
                    .setName("Invalid ID format")
                    .setDescription("")
                    .setPrice(0.0)
                    .setStock(0)
                    // .setSellerEmail("seller@groupbuy.com")
                    .setSellerEmail("bunnyje03@gmail.com")
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        ProductResponse.Builder builder = ProductResponse.newBuilder();

        if (productOpt.isPresent()) {
            Product p = productOpt.get();
            builder.setProductId(String.valueOf(p.getId())) // ✅ changed
                   .setName(p.getName())
                   .setDescription(p.getDescription())
                   .setPrice(p.getPrice())
                   .setStock(p.getStock())
                //    .setSellerEmail("seller@groupbuy.com");
                   .setSellerEmail("bunnyje03@gmail.com");
        } else {
            builder.setProductId(request.getProductId()) // ✅ changed
                   .setName("Not found")
                   .setDescription("")
                   .setPrice(0.0)
                   .setStock(0)
                //    .setSellerEmail("seller@groupbuy.com");
                   .setSellerEmail("bunnyje03@gmail.com");
        }

        responseObserver.onNext(builder.build());
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 2. List All Products
    // ---------------------------------------------------------------------
    @Override
    public void listProducts(com.google.protobuf.Empty request, StreamObserver<ProductList> responseObserver) {
        Iterable<Product> products = productRepository.findAll();
        ProductList.Builder listBuilder = ProductList.newBuilder();

        for (Product p : products) {
            listBuilder.addProducts(ProductResponse.newBuilder()
                    .setProductId(String.valueOf(p.getId())) // ✅ changed
                    .setName(p.getName())
                    .setDescription(p.getDescription())
                    .setPrice(p.getPrice())
                    .setStock(p.getStock())
                    // .setSellerEmail("seller@groupbuy.com")
                    .setSellerEmail("bunnyje03@gmail.com")
                    .build());
        }

        responseObserver.onNext(listBuilder.build());
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 3. Get Product Details (identical to getProduct, but with sellerEmail)
    // ---------------------------------------------------------------------
    @Override
    public void getProductDetails(ProductRequest request, StreamObserver<ProductResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(ProductResponse.newBuilder()
                    .setProductId(request.getProductId()) // ✅ changed
                    .setName("Invalid ID format")
                    .setDescription("")
                    .setPrice(0.0)
                    .setStock(0)
                    // .setSellerEmail("seller@groupbuy.com")
                    .setSellerEmail("bunnyje03@gmail.com")
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        ProductResponse.Builder builder = ProductResponse.newBuilder();

        if (productOpt.isPresent()) {
            Product p = productOpt.get();
            builder.setProductId(String.valueOf(p.getId())) // ✅ changed
                .setName(p.getName())
                .setDescription(p.getDescription())
                .setPrice(p.getPrice())
                .setStock(p.getStock())
                // .setSellerEmail("seller@groupbuy.com");
                .setSellerEmail("bunnyje03@gmail.com");
        } else {
            builder.setProductId(request.getProductId()) // ✅ changed
                .setName("Not found")
                .setDescription("")
                .setPrice(0.0)
                .setStock(0)
                // .setSellerEmail("seller@groupbuy.com");
                .setSellerEmail("bunnyje03@gmail.com");
        }

        responseObserver.onNext(builder.build());
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 4. Check Stock Availability
    // ---------------------------------------------------------------------
    @Override
    public void checkStock(StockRequest request, StreamObserver<StockResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        if (productOpt.isEmpty()) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
        } else {
            Product product = productOpt.get();
            boolean available = product.getStock() >= request.getQuantity();
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(available)
                    .setRemainingStock(product.getStock())
                    .build());
        }
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 5. Reduce Stock Permanently
    // ---------------------------------------------------------------------
    @Override
    public void reduceStock(ReduceStockRequest request, StreamObserver<StockResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        if (productOpt.isEmpty()) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
        } else {
            Product product = productOpt.get();
            int newStock = Math.max(0, product.getStock() - request.getQuantity());
            product.setStock(newStock);
            productRepository.save(product);

            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(newStock > 0)
                    .setRemainingStock(newStock)
                    .build());
        }
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 6. Reserve Stock Temporarily
    // ---------------------------------------------------------------------
    @Transactional
    @Override
    public void reserveStock(StockRequest request, StreamObserver<StockResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        if (productOpt.isEmpty()) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Product product = productOpt.get();
        if (product.getStock() < request.getQuantity()) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(product.getStock())
                    .build());
            responseObserver.onCompleted();
            return;
        }

        product.setStock(product.getStock() - request.getQuantity());
        product.setReserved(product.getReserved() + request.getQuantity());
        productRepository.save(product);

        responseObserver.onNext(StockResponse.newBuilder()
                .setAvailable(true)
                .setRemainingStock(product.getStock())
                .build());
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 7. Release Reserved Stock
    // ---------------------------------------------------------------------
    @Override
    public void releaseStock(StockRequest request, StreamObserver<StockResponse> responseObserver) {
        Long productId;
        try {
            productId = Long.parseLong(request.getProductId());
        } catch (NumberFormatException e) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Optional<Product> productOpt = productRepository.findById(productId);
        if (productOpt.isEmpty()) {
            responseObserver.onNext(StockResponse.newBuilder()
                    .setAvailable(false)
                    .setRemainingStock(0)
                    .build());
            responseObserver.onCompleted();
            return;
        }

        Product product = productOpt.get();
        int toRelease = Math.min(request.getQuantity(), product.getReserved());
        product.setStock(product.getStock() + toRelease);
        product.setReserved(product.getReserved() - toRelease);
        productRepository.save(product);

        responseObserver.onNext(StockResponse.newBuilder()
                .setAvailable(true)
                .setRemainingStock(product.getStock())
                .build());
        responseObserver.onCompleted();
    }

    // ---------------------------------------------------------------------
    // 8. Reflection Service (for grpcurl / debugging)
    // ---------------------------------------------------------------------
    @Bean
    public io.grpc.BindableService protoReflectionService() {
        return ProtoReflectionService.newInstance();
    }
}
