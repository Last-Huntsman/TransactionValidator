package ru.zyuzyukov.rules_engine_service.kafka;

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

    public HttpStatus send(String message) throws Exception {
        try {
            log.info("------------------------");
            log.info("Rules producer send message: {}", message);
            kafkaTemplate.send(topicName, message).get();
            log.info("------------------------");
            log.info("------------------------");
            log.info("");

            return HttpStatus.ACCEPTED;
        } catch (Exception e) {
            throw new Exception("Не удалось отправить сообщение в Kafka" + e.getMessage());
        }

    }
}

