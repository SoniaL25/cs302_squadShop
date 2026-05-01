package com.gb.payment.model;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "api_credentials")
@NoArgsConstructor
@AllArgsConstructor
@Data
public class ApiCredential {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String email;
    private String apiKey;

}
