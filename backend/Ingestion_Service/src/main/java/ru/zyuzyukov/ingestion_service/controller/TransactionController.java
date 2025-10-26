package ru.zyuzyukov.ingestion_service.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.service.TransactionService;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.Timer;
import io.micrometer.core.instrument.MeterRegistry;

@RestController
@RequestMapping("/api/ingestion-service")
@Slf4j
public class TransactionController {

    private final TransactionService service;
    private final MeterRegistry registry;

    private final Counter receiveCounter;
    private final Timer receiveTimer;

    public TransactionController(TransactionService service, MeterRegistry registry) {
        this.service = service;
        this.registry = registry;

        this.receiveCounter = Counter.builder("transaction.controller.receive.count")
                .description("Number of transactions received by controller")
                .register(registry);

        this.receiveTimer = Timer.builder("transaction.controller.receive.time")
                .description("Time spent receiving transactions in controller")
                .register(registry);
    }

    @PostMapping
    public ResponseEntity<String> receiveTransaction(@Valid @RequestBody TransactionDto transactionDto) {
        return receiveTimer.record(() -> {
            log.info("Received new transaction with id: {}", transactionDto.getTransactionId());
            log.debug("Full transaction payload: {}", transactionDto);

            service.process(transactionDto);

            receiveCounter.increment(); // увеличиваем счетчик после успешного вызова
            log.info("Transaction {} processed successfully", transactionDto.getTransactionId());
            return ResponseEntity.ok("Transaction received successfully!");
        });
    }
}
