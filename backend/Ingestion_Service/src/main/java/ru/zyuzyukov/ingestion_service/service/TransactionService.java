package ru.zyuzyukov.ingestion_service.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.kafka.Producer;

import java.util.concurrent.TimeUnit;

@Slf4j
@Service
public class TransactionService {

    private final Producer producer;
    private final ObjectMapper mapper;
    private final MeterRegistry registry;

    // Счетчик количества обработанных транзакций
    private final Counter transactionCounter;
    // Таймер времени обработки
    private final Timer transactionTimer;

    public TransactionService(Producer producer, ObjectMapper mapper, MeterRegistry registry) {
        this.producer = producer;
        this.mapper = mapper;
        this.registry = registry;

        this.transactionCounter = Counter.builder("transaction.service.process.count")
                .description("Number of processed transactions")
                .register(registry);

        this.transactionTimer = Timer.builder("transaction.service.process.time")
                .description("Time spent processing transactions")
                .register(registry);
    }

    public void process(TransactionDto dto) {
        transactionTimer.record(() -> {
            try {
                String message = mapper.writeValueAsString(dto);
                log.debug("Prepared transaction JSON: {}", message);
                log.info("Sending transaction to Kafka");
                producer.send(message);
                transactionCounter.increment(); // увеличиваем счетчик после успешной отправки
            } catch (Exception e) {
                log.error("Failed to send transaction to Kafka: {}", e.getMessage(), e);
                throw new RuntimeException(e);
            }
        });
    }
}
