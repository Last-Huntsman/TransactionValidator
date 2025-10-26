package ru.zyuzyukov.rules_engine_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;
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
@RequiredArgsConstructor
public class RulesEngineService {
//    @PostConstruct
//    public void testRule() {
//        TransactionDto t = new TransactionDto();
//        t.setAmount(2000.0);
//        StandardEvaluationContext ctx = new StandardEvaluationContext(t);
//        ExpressionParser parser = new SpelExpressionParser();
//        Boolean result = parser.parseExpression("amount > 1000").getValue(ctx, Boolean.class);
//        log.info("Test SpEL result: {}", result);
//    }

    private final RuleRepository ruleRepository;
    private final ExpressionParser parser = new SpelExpressionParser();
    private final ObjectMapper objectMapper;
    private final KafkaProducer kafkaProducer;

    /**
     * Преобразует JSON из Kafka в TransactionDto
     */
    private TransactionDto parseTransactionDto(String json) {
        try {
            return objectMapper.readValue(json, TransactionDto.class);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad transaction JSON", e);
        }
    }

    /**
     * Преобразует объект ResponseDto в JSON для отправки обратно в Kafka
     */
    private String toJson(ResponseDto response) {
        try {
            return objectMapper.writeValueAsString(response);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad response JSON", e);
        }
    }

    /**
     * Основной метод — проверяет транзакцию по всем активным правилам и отсылает результат
     */
    @Timed(value = "rules.evaluate.time", description = "Время выполнения evaluate")
    @Counted(value = "rules.evaluate.count", description = "Количество вызовов evaluate")
    public void evaluate(String json) {
        TransactionDto transaction = parseTransactionDto(json);
        List<Rule> rules = ruleRepository.findByActiveTrue();
        List<String> triggeredRules = new ArrayList<>();
        log.info(rules.toString());
        for (Rule rule : rules) {
            try {
                StandardEvaluationContext context = new StandardEvaluationContext(transaction);
                Expression exp = parser.parseExpression(rule.getExpression());
                Boolean result = exp.getValue(context, Boolean.class);
                log.debug("Rule [{}] evaluated to {}", rule.getName(), result);  // DEBUG
                if (Boolean.TRUE.equals(result)) {
                    triggeredRules.add(rule.getName() + ": " + rule.getExpression());
                }
            } catch (Exception e) {
                log.error("Failed to evaluate rule [{}]: {}", rule.getName(), e.getMessage(), e);  // ERROR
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
            log.info("Sending rules evaluation result to Kafka");  // INFO
            log.debug("Rules evaluation JSON: {}", responseJson);  // DEBUG
            kafkaProducer.send(responseJson);
        } catch (Exception e) {
            log.error("Failed to send rules evaluation result to Kafka: {}", e.getMessage(), e);  // ERROR
        }
    }
}
