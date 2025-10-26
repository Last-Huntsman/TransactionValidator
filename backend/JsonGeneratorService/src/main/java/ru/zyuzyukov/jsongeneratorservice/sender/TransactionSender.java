package ru.zyuzyukov.jsongeneratorservice.sender;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import ru.zyuzyukov.jsongeneratorservice.dto.TransactionDto;

import java.util.concurrent.TimeUnit;

@Service
@Slf4j
public class TransactionSender {

    private final RestTemplate restTemplate;
    private final MeterRegistry registry;

    // Счетчик количества отправленных транзакций
    private final Counter transactionSendCounter;
    // Таймер времени отправки
    private final Timer transactionSendTimer;

    private final String TARGET_URL = "http://ingestion-service:8080/api/ingestion-service";

    public TransactionSender(RestTemplate restTemplate, MeterRegistry registry) {
        this.restTemplate = restTemplate;
        this.registry = registry;

        this.transactionSendCounter = Counter.builder("transaction.sender.count")
                .description("Number of transactions sent")
                .register(registry);

        this.transactionSendTimer = Timer.builder("transaction.sender.time")
                .description("Time spent sending transactions")
                .register(registry);
    }

    public void send(TransactionDto transaction) {
        transactionSendTimer.record(() -> {
            try {
                HttpHeaders headers = new HttpHeaders();
                headers.setContentType(MediaType.APPLICATION_JSON);
                HttpEntity<TransactionDto> request = new HttpEntity<>(transaction, headers);

                log.debug("Sending transaction to Ingestion Service: {}", transaction);

                restTemplate.postForEntity(TARGET_URL, request, String.class);
                transactionSendCounter.increment(); // увеличиваем счетчик после успешной отправки

            } catch (Exception e) {
                log.error("Failed to send transaction to Ingestion Service: {}", e.getMessage(), e);
                // Можно добавить счетчик ошибок при необходимости
                throw new RuntimeException(e);
            }
        });
    }
}