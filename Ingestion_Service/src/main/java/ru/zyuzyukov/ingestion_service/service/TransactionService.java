package ru.zyuzyukov.ingestion_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.util.JSONPObject;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.ingestion_service.dto.TransactionDto;
import ru.zyuzyukov.ingestion_service.kafka.Producer;

@Service
@RequiredArgsConstructor
public class TransactionService {
    private final Producer producer;
    public void  process(TransactionDto dto){
        ObjectMapper mapper = new ObjectMapper();
        try {
            String message= mapper.writeValueAsString(dto);
            producer.send(message);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }

    }
}
