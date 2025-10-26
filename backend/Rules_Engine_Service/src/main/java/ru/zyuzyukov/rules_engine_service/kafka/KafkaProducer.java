package ru.zyuzyukov.rules_engine_service.kafka;

import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;

@Component
@Slf4j
@RequiredArgsConstructor
public class KafkaProducer {

    @Value("${spring.kafka.producer.topic-name}")
    private String topicName;

    private final KafkaTemplate<String, String> kafkaTemplate;
    @Timed(value = "kafka.producer.send.time", description = "Time spent sending Kafka messages")
    @Counted(value = "kafka.producer.send.count", description = "Number of Kafka messages sent")

    public HttpStatus send(String message) throws Exception {
        try {
            log.info("Sending message to Kafka topic '{}'", topicName);  // INFO — факт отправки
            log.debug("Message content: {}", message);                  // DEBUG — полный JSON

            kafkaTemplate.send(topicName, message).get();               // синхронная отправка

            log.info("Message successfully sent to Kafka topic '{}'", topicName); // INFO
            return HttpStatus.ACCEPTED;
        } catch (Exception e) {
            log.error("Failed to send message to Kafka: {}", e.getMessage(), e);  // ERROR
            throw new Exception("Не удалось отправить сообщение в Kafka: " + e.getMessage(), e);
        }
    }
}
