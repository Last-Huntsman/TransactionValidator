package ru.zyuzyukov.rules_engine_service.kafka;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;
import ru.zyuzyukov.rules_engine_service.service.RulesEngineService;

@Component
@Slf4j
public class KafkaConsumer {
    private final RulesEngineService service;
    private final MeterRegistry registry;

    private final Counter listenerCounter;
    private final Timer listenerTimer;

    public KafkaConsumer(RulesEngineService service, MeterRegistry registry) {
        this.service = service;
        this.registry = registry;

        this.listenerCounter = Counter.builder("kafka.consumer.listener.count")
                .description("Number of Kafka messages processed")
                .register(registry);

        this.listenerTimer = Timer.builder("kafka.consumer.listener.time")
                .description("Time spent processing Kafka messages")
                .register(registry);
    }

    @KafkaListener(
            topics = "${spring.kafka.consumer.topic-name}",
            groupId = "${spring.kafka.consumer.group-id}"
    )
    public void listener(String data) {
        listenerTimer.record(() -> {
            log.info("Received message from Kafka");
            log.debug("Message content: {}", data);
            service.evaluate(data);
            listenerCounter.increment();
        });
    }
}