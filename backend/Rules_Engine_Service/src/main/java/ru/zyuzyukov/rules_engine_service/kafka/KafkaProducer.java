package ru.zyuzyukov.rules_engine_service.kafka;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

import java.util.concurrent.TimeUnit;

@Component
@Slf4j
public class KafkaProducer {

    @Value("${spring.kafka.producer.topic-name}")
    private String topicName;

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final MeterRegistry registry;

    private final Counter sendCounter;
    private final Timer sendTimer;

    public KafkaProducer(KafkaTemplate<String, String> kafkaTemplate, MeterRegistry registry) {
        this.kafkaTemplate = kafkaTemplate;
        this.registry = registry;

        this.sendCounter = Counter.builder("kafka.producer.send.count")
                .description("Number of Kafka messages sent")
                .register(registry);

        this.sendTimer = Timer.builder("kafka.producer.send.time")
                .description("Time spent sending Kafka messages")
                .register(registry);
    }

    public HttpStatus send(String message) throws Exception {
        return sendTimer.record(() -> {
            try {
                log.info("Sending message to Kafka topic '{}'", topicName);
                log.debug("Message content: {}", message);

                kafkaTemplate.send(topicName, message).get();

                log.info("Message successfully sent to Kafka topic '{}'", topicName);
                sendCounter.increment();
                return HttpStatus.ACCEPTED;
            } catch (Exception e) {
                log.error("Failed to send message to Kafka: {}", e.getMessage(), e);
                throw new RuntimeException("Не удалось отправить сообщение в Kafka: " + e.getMessage(), e);
            }
        });
    }
}