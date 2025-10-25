package ru.zyuzyukov.rules_engine_service.kafka;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import ru.zyuzyukov.rules_engine_service.service.RulesEngineService;

@Component
@Slf4j
@RequiredArgsConstructor
public class KafkaConsumer {
    private final RulesEngineService service;
    @KafkaListener(
            topics = "${spring.kafka.consumer.topic-name}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void listener(String data) {
        log.info("Received message from Kafka");  // INFO
        log.debug("Message content: {}", data);  // DEBUG — содержимое JSON
        service.evaluate(data);
    }

}