package ru.zyuzyukov.ingestion_service.controller;

import com.fasterxml.jackson.databind.util.JSONPObject;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.service.TransactionService;

@RestController

@RequestMapping("/api/ingestion-service")
@RequiredArgsConstructor
public class TransactionController {
    private final TransactionService service;
    @PostMapping
    public ResponseEntity<String> receiveTransaction(@Valid @RequestBody TransactionDto transactionDto) {
        service.process(transactionDto);

        return ResponseEntity.ok("Transaction received successfully!");
    }
}
