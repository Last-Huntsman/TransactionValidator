package ru.zyuzyukov.ingestion_service.kafka;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;


@Component
@Slf4j
@RequiredArgsConstructor
public class Producer {
    @Value("${spring.kafka.producer.topic-name-one}")
    private String topicNameOne;
    @Value("${spring.kafka.producer.topic-name-two}")
    private String topicNameTwo;
    private final KafkaTemplate<String, String> kafkaTemplate;

    public void send(String message) throws Exception {
        try {
            log.info("------------------------");
            log.info("Ingestion producer send message: {}", message);
            kafkaTemplate.send(topicNameOne, message).get();
            kafkaTemplate.send(topicNameTwo, message).get();
            log.info("------------------------");
        } catch (Exception e) {
            throw new Exception("Не удалось отправить сообщение в Kafka" + e.getMessage());
        }

    }
}
