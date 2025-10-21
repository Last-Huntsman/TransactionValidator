package ru.zyuzyukov.ingestion_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.util.JSONPObject;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.kafka.Producer;
@Slf4j
@Service
@RequiredArgsConstructor
public class TransactionService {

    private final Producer producer;
    private final ObjectMapper mapper; // Spring Boot ObjectMapper с JavaTimeModule

    public void process(TransactionDto dto) {
        try {
            String message = mapper.writeValueAsString(dto);
            log.info("send message");
            producer.send(message);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }
}
