package ru.zyuzyukov.saving_db_service.kafka;

import io.micrometer.observation.annotation.Observed;
import io.micrometer.core.annotation.Timed;
import io.micrometer.core.annotation.Counted;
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
    @Timed(value = "kafka.consumer.processing.time", description = "Time taken to process a Kafka message")
    @Counted(value = "kafka.consumer.messages.total", description = "Total number of Kafka messages consumed")
    public void listener(String data) {
        log.debug("Received Kafka message: {}", data);

        try {
            service.process(data);
            log.info("Successfully processed message with TransactionService");
        } catch (Exception e) {
            log.error("Failed to process message: {}", e.getMessage(), e);
        }
    }
}
