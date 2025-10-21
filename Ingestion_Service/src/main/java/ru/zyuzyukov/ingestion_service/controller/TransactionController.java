package ru.zyuzyukov.ingestion_service.controller;

import com.fasterxml.jackson.databind.util.JSONPObject;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.service.TransactionService;

@Controller
@RequestMapping("/ingection-service")
@RequiredArgsConstructor
public class TransactionController {
    private final TransactionService service;
    @PostMapping
    public ResponseEntity<String> receiveTransaction(@Valid @RequestBody TransactionDto transactionDto) {
        service.process(transactionDto);

        return ResponseEntity.ok("Transaction received successfully!");
    }
}
