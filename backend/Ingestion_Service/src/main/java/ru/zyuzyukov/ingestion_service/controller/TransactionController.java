package ru.zyuzyukov.ingestion_service.controller;

import com.fasterxml.jackson.databind.util.JSONPObject;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.service.TransactionService;
import io.micrometer.core.annotation.Timed;

@RestController
@RequestMapping("/api/ingestion-service")
@RequiredArgsConstructor
@Slf4j
public class TransactionController {

    private final TransactionService service;

    @Timed(value = "transaction.controller.receive.time", description = "Time spent receiving transactions")
    @PostMapping
    public ResponseEntity<String> receiveTransaction(@Valid @RequestBody TransactionDto transactionDto) {
        log.info("Received new transaction with id: {}", transactionDto.getTransactionId());
        log.debug("Full transaction payload: {}", transactionDto);

        service.process(transactionDto);

        log.info("Transaction {} processed successfully", transactionDto.getTransactionId());
        return ResponseEntity.ok("Transaction received successfully!");
    }
}