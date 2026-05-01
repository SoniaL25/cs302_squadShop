package com.gb.payment.repo;

import com.gb.payment.model.ApiCredential;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.Optional;

public interface ApiCredentialRepository extends JpaRepository<com.gb.payment.model.ApiCredential, Long> {
    Optional<ApiCredential> findByEmail(String email);
}