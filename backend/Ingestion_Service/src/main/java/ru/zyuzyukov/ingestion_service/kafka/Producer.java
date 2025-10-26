package ru.zyuzyukov.ingestion_service.kafka;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;

@Component
@Slf4j
@RequiredArgsConstructor
public class Producer {

    @Value("${spring.kafka.producer.topic-name-one}")
    private String topicNameOne;
    @Value("${spring.kafka.producer.topic-name-two}")
    private String topicNameTwo;

    private final KafkaTemplate<String, String> kafkaTemplate;

    @Timed(value = "transaction.producer.send.time", description = "Time spent sending transactions to Kafka")
    @Counted(value = "transaction.producer.send.count", description = "Number of transactions sent to Kafka")
    public void send(String message) throws Exception {
        try {
            log.debug("Kafka producer payload: {}", message);
            kafkaTemplate.send(topicNameOne, message);
            kafkaTemplate.send(topicNameTwo, message);
            log.info("Message sent to topics: {} and {}", topicNameOne, topicNameTwo);
        } catch (Exception e) {
            log.error("Failed to send message to Kafka: {}", e.getMessage(), e);
            throw new Exception("Не удалось отправить сообщение в Kafka", e);
        }
    }
}
