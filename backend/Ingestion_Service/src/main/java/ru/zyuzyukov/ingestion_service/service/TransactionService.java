package ru.zyuzyukov.ingestion_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.util.JSONPObject;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.kafka.Producer;
import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;

@Slf4j
@Service
@RequiredArgsConstructor
public class TransactionService {

    private final Producer producer;
    private final ObjectMapper mapper;

    @Timed(value = "transaction.service.process.time", description = "Time spent processing transactions")
    @Counted(value = "transaction.service.process.count", description = "Number of processed transactions")
    public void process(TransactionDto dto) {
        try {
            String message = mapper.writeValueAsString(dto);
            log.debug("Prepared transaction JSON: {}", message);
            log.info("Sending transaction to Kafka");
            producer.send(message);
        } catch (Exception e) {
            log.error("Failed to send transaction to Kafka: {}", e.getMessage(), e);
            throw new RuntimeException(e);
        }
    }
}
