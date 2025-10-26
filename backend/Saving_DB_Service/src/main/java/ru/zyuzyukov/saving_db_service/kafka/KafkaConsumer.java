package ru.zyuzyukov.saving_db_service.kafka;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import ru.zyuzyukov.saving_db_service.service.TransactionService;

@Component
@Slf4j
public class KafkaConsumer {

    private final TransactionService service;
    private final MeterRegistry registry;

    private final Counter messagesCounter;
    private final Timer processingTimer;

    public KafkaConsumer(TransactionService service, MeterRegistry registry) {
        this.service = service;
        this.registry = registry;

        this.messagesCounter = Counter.builder("kafka.consumer.messages.total")
                .description("Total number of Kafka messages consumed")
                .register(registry);

        this.processingTimer = Timer.builder("kafka.consumer.processing.time")
                .description("Time taken to process a Kafka message")
                .register(registry);
    }

    @KafkaListener(
            topics = "${spring.kafka.consumer.topic-name}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void listener(String data) {
        processingTimer.record(() -> {
            log.debug("Received Kafka message: {}", data);

            try {
                service.process(data);
                log.info("Successfully processed message with TransactionService");
                messagesCounter.increment();
            } catch (Exception e) {
                log.error("Failed to process message: {}", e.getMessage(), e);
            }
        });
    }
}