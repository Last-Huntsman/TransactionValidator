package ru.zyuzyukov.jsongeneratorservice.sender;

import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import ru.zyuzyukov.jsongeneratorservice.dto.TransactionDto;

@Service
@RequiredArgsConstructor
@Slf4j
public class TransactionSender {

    private final RestTemplate restTemplate;

    private final String TARGET_URL = "http://ingestion-service:8080/api/ingestion-service";

    @Timed(value = "transaction.sender.time", description = "Time spent sending transactions")
    @Counted(value = "transaction.sender.count", description = "Number of transactions sent")
    public void send(TransactionDto transaction) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<TransactionDto> request = new HttpEntity<>(transaction, headers);

        log.debug("Sending transaction to Ingestion Service: {}", transaction);

        restTemplate.postForEntity(TARGET_URL, request, String.class);
    }
}
