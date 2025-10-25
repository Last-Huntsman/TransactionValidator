package ru.zyuzyukov.saving_db_service.kafka;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import ru.zyuzyukov.saving_db_service.service.TransactionService;

@Component
@Slf4j
@RequiredArgsConstructor
public class KafkaConsumer {
    private final TransactionService service;
    @KafkaListener(
            topics = "${spring.kafka.consumer.topic-name}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void listener(String data) {
        log.info("");
        log.info("-----------------------------------------------------");
        log.info("Received message: {}", data);
        log.info("-----------------------------------------------------");

        service.process(data);
    }
}