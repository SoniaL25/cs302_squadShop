// package com.cs302.catalog.config;

// import org.springframework.context.annotation.Profile;
// import org.springframework.stereotype.Component;

// import com.cs302.catalog.model.Product;
// import com.cs302.catalog.repository.ProductRepository;

// import jakarta.annotation.PostConstruct;


// @Profile("!test") // disable DataSeeder when profile is "test"
// @Component
// public class DataSeeder {

//     private final ProductRepository productRepository;

//     public DataSeeder(ProductRepository productRepository) {
//         this.productRepository = productRepository;
//     }

//     @PostConstruct
//     public void seedData() {
//         if (productRepository.count() == 0) {
//             Product p1 = new Product();
//             p1.setName("Apple from Korea");
//             p1.setDescription("Fresh premium Korean apples");
//             p1.setPrice(30.0);
//             p1.setStock(50);

//             Product p2 = new Product();
//             p2.setName("Banana from Philippines");
//             p2.setDescription("Sweet Davao bananas");
//             p2.setPrice(10.0);
//             p2.setStock(100);

//             productRepository.save(p1);
//             productRepository.save(p2);

//             System.out.println("✅ Seeded sample products!");
//         }
//     }
// }
