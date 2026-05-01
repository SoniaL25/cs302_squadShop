package com.cs302.catalog.repository;

import com.cs302.catalog.model.Product;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ProductRepository extends JpaRepository<Product, Long> {
}

//this lets spring data jpa automatically create CRUD operation for product entity