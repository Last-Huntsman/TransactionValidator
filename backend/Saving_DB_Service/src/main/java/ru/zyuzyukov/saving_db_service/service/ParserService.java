package ru.zyuzyukov.saving_db_service.service;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import ru.zyuzyukov.saving_db_service.dto.MLServiceResultDto;
import ru.zyuzyukov.saving_db_service.dto.ResponseDto;
import ru.zyuzyukov.saving_db_service.dto.TransactionDto;

@Slf4j
@Service
@RequiredArgsConstructor
public class ParserService {

    private final ObjectMapper objectMapper;

    public TransactionDto parseTransaction(String json) {
        try {
            return objectMapper.readValue(json, TransactionDto.class);
        } catch (JsonProcessingException e) {
            log.error("Bad Transaction JSON: {}", json, e);
            throw new IllegalArgumentException("Bad Transaction JSON", e);
        }
    }

    public ResponseDto parseRulesEngine(String json) {
        try {
            return objectMapper.readValue(json, ResponseDto.class);
        } catch (JsonProcessingException e) {
            log.error("Bad RulesEngine JSON: {}", json, e);
            throw new IllegalArgumentException("Bad RulesEngine JSON", e);
        }
    }

    public MLServiceResultDto parseMLService(String json) {
        try {
            return objectMapper.readValue(json, MLServiceResultDto.class);
        } catch (JsonProcessingException e) {
            log.error("Bad MLService JSON: {}", json, e);
            throw new IllegalArgumentException("Bad MLService JSON", e);
        }
    }

    /**
     * Быстрый способ определить тип сообщения
     */
    public MessageType detectMessageType(String json) {
        try {
            JsonNode root = objectMapper.readTree(json);
            log.debug("Raw message JSON: {}", root.toString());

            if (root.has("nameService") && !root.get("nameService").isNull()) {
                log.info("Detected message type: RULES_ENGINE");
                return MessageType.RULES_ENGINE;
            } else if (root.has("source") && "ml_service".equals(root.get("source").asText())) {
                log.info("Detected message type: ML_SERVICE");
                return MessageType.ML_SERVICE;
            } else {
                log.info("Detected message type: TRANSACTION");
                return MessageType.TRANSACTION;
            }

        } catch (Exception e) {
            log.error("Failed to detect message type: {}", json, e);
            return MessageType.UNKNOWN;
        }
    }

    public enum MessageType {
        TRANSACTION,
        RULES_ENGINE,
        ML_SERVICE,
        UNKNOWN
    }
}
