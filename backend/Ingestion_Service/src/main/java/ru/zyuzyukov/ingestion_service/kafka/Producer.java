package ru.zyuzyukov.ingestion_service.kafka;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.Timer;
import io.micrometer.core.instrument.MeterRegistry;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
@Slf4j
public class Producer {

    @Value("${spring.kafka.producer.topic-name-one}")
    private String topicNameOne;

    @Value("${spring.kafka.producer.topic-name-two}")
    private String topicNameTwo;

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final MeterRegistry registry;

    private final Counter sendCounter;
    private final Timer sendTimer;

    public Producer(KafkaTemplate<String, String> kafkaTemplate, MeterRegistry registry) {
        this.kafkaTemplate = kafkaTemplate;
        this.registry = registry;

        this.sendCounter = Counter.builder("transaction.producer.send.count")
                .description("Number of transactions sent to Kafka")
                .register(registry);

        this.sendTimer = Timer.builder("transaction.producer.send.time")
                .description("Time spent sending transactions to Kafka")
                .register(registry);
    }

    public void send(String message) throws Exception {
        sendTimer.record(() -> {
            try {
                log.debug("Kafka producer payload: {}", message);
                kafkaTemplate.send(topicNameOne, message);
                kafkaTemplate.send(topicNameTwo, message);
                log.info("Message sent to topics: {} and {}", topicNameOne, topicNameTwo);
                sendCounter.increment();
            } catch (Exception e) {
                log.error("Failed to send message to Kafka: {}", e.getMessage(), e);
                throw new RuntimeException("Не удалось отправить сообщение в Kafka", e);
            }
        });
    }
}
