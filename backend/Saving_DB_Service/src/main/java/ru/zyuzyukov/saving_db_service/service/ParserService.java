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
            throw new IllegalArgumentException("Bad Transaction JSON", e);
        }
    }

    public ResponseDto parseRulesEngine(String json) {
        try {
            return objectMapper.readValue(json, ResponseDto.class);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad RulesEngine JSON", e);
        }
    }

    public MLServiceResultDto parseMLService(String json) {
        try {
            return objectMapper.readValue(json, MLServiceResultDto.class);
        } catch (JsonProcessingException e) {
            throw new IllegalArgumentException("Bad MLService JSON", e);
        }
    }

    /**
     * Быстрый способ определить тип сообщения
     */
    public MessageType detectMessageType(String json) {
        try {
            JsonNode root = objectMapper.readTree(json);
            log.info("---------------------------------------------");
            log.info("Обрабатываем : {}", root.toString());
            if (root.has("nameService") && !root.get("nameService").isNull()) {
                log.info("тип RULES ENGINE");
                return MessageType.RULES_ENGINE;
            } else if (root.has("source") && "ml_service".equals(root.get("source").asText())) {
                log.info("тип ML SERVICE");
                return MessageType.ML_SERVICE;
            } else {
                log.info("тип TRANSACTION");
                return MessageType.TRANSACTION;
            }


        } catch (Exception e) {
            return MessageType.UNKNOWN;
        }
        finally {
            log.info("---------------------------------------------");
        }

    }

    public enum MessageType {
        TRANSACTION,
        RULES_ENGINE,
        ML_SERVICE,
        UNKNOWN
    }
}
