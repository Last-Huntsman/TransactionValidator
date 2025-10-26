package ru.zyuzyukov.rules_engine_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.expression.Expression;
import org.springframework.expression.ExpressionParser;
import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.expression.spel.support.StandardEvaluationContext;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.rules_engine_service.dto.ResponseDto;
import ru.zyuzyukov.rules_engine_service.dto.TransactionDto;
import ru.zyuzyukov.rules_engine_service.kafka.KafkaProducer;
import ru.zyuzyukov.rules_engine_service.model.Rule;
import ru.zyuzyukov.rules_engine_service.repository.RuleRepository;

import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
@Slf4j
public class RulesEngineService {

    private final RuleRepository ruleRepository;
    private final ExpressionParser parser = new SpelExpressionParser();
    private final ObjectMapper objectMapper;
    private final KafkaProducer kafkaProducer;
    private final MeterRegistry registry;

    private final Counter evaluateCounter;
    private final Timer evaluateTimer;

    public RulesEngineService(RuleRepository ruleRepository, ObjectMapper objectMapper,
                              KafkaProducer kafkaProducer, MeterRegistry registry) {
        this.ruleRepository = ruleRepository;
        this.objectMapper = objectMapper;
        this.kafkaProducer = kafkaProducer;
        this.registry = registry;

        this.evaluateCounter = Counter.builder("rules.evaluate.count")
                .description("Количество вызовов evaluate")
                .register(registry);

        this.evaluateTimer = Timer.builder("rules.evaluate.time")
                .description("Время выполнения evaluate")
                .register(registry);
    }

    public ResponseDto evaluateTransaction(TransactionDto transaction) {
        List<Rule> rules = ruleRepository.findByActiveTrue();
        List<String> triggeredRules = new ArrayList<>();
        log.info("Evaluating transaction {} against {} active rules.", transaction.getTransactionId(), rules.size());

        for (Rule rule : rules) {
            try {
                StandardEvaluationContext context = new StandardEvaluationContext(transaction);
                Expression exp = parser.parseExpression(rule.getExpression());
                Boolean result = exp.getValue(context, Boolean.class);
                log.debug("Rule [{}] evaluated to {}", rule.getName(), result);
                if (Boolean.TRUE.equals(result)) {
                    triggeredRules.add(rule.getName() + ": " + rule.getExpression());
                }
            } catch (Exception e) {
                log.error("Failed to evaluate rule [{}]: {}", rule.getName(), e.getMessage(), e);
            }
        }

        ResponseDto response = new ResponseDto();
        response.setId(transaction.getTransactionId());
        response.setNameService("Rules_Engine");
        response.setSuccess(triggeredRules.isEmpty());
        response.setDescription(triggeredRules.isEmpty()
                ? "All rules passed"
                : triggeredRules.stream().collect(Collectors.joining("\n")));
        
        return response;
    }

    private TransactionDto parseTransactionDto(String json) {
        try {
            return objectMapper.readValue(json, TransactionDto.class);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad transaction JSON", e);
        }
    }

    private String toJson(ResponseDto response) {
        try {
            return objectMapper.writeValueAsString(response);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad response JSON", e);
        }
    }

    public void evaluate(String json) {
        evaluateTimer.record(() -> {
            TransactionDto transaction = parseTransactionDto(json);
            List<Rule> rules = ruleRepository.findByActiveTrue();
            List<String> triggeredRules = new ArrayList<>();
            log.info(rules.toString());

            for (Rule rule : rules) {
                try {
                    StandardEvaluationContext context = new StandardEvaluationContext(transaction);
                    Expression exp = parser.parseExpression(rule.getExpression());
                    Boolean result = exp.getValue(context, Boolean.class);
                    log.debug("Rule [{}] evaluated to {}", rule.getName(), result);
                    if (Boolean.TRUE.equals(result)) {
                        triggeredRules.add(rule.getName() + ": " + rule.getExpression());
                    }
                } catch (Exception e) {
                    log.error("Failed to evaluate rule [{}]: {}", rule.getName(), e.getMessage(), e);
                }
            }

            ResponseDto response = new ResponseDto();
            response.setId(transaction.getTransactionId());
            response.setNameService("Rules_Engine");
            response.setSuccess(triggeredRules.isEmpty());
            response.setDescription(triggeredRules.isEmpty()
                    ? "All rules passed"
                    : triggeredRules.stream().collect(Collectors.joining("\n")));

            try {
                String responseJson = toJson(response);
                log.info("Sending rules evaluation result to Kafka");
                log.debug("Rules evaluation JSON: {}", responseJson);
                kafkaProducer.send(responseJson);
            } catch (Exception e) {
                log.error("Failed to send rules evaluation result to Kafka: {}", e.getMessage(), e);
            }

            evaluateCounter.increment();
        });
    }
}