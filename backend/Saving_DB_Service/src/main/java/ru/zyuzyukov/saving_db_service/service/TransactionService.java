package ru.zyuzyukov.saving_db_service.service;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import ru.zyuzyukov.saving_db_service.dto.MLServiceResultDto;
import ru.zyuzyukov.saving_db_service.dto.ResponseDto;
import ru.zyuzyukov.saving_db_service.dto.TransactionDto;
import ru.zyuzyukov.saving_db_service.model.Transaction;
import ru.zyuzyukov.saving_db_service.repository.TransactionRepository;

import java.util.Optional;
import java.util.UUID;

@Service
@Slf4j
@RequiredArgsConstructor
public class TransactionService {

    private final TransactionRepository transactionRepository;
    private final ParserService parserService;

    @Transactional
    public void process(String data) {
        try {
            ParserService.MessageType type = parserService.detectMessageType(data);

            switch (type) {
                case TRANSACTION -> createTransaction(parserService.parseTransaction(data));
                case RULES_ENGINE -> handleRulesEngine(parserService.parseRulesEngine(data));
                case ML_SERVICE -> handleMLService(parserService.parseMLService(data));
                default -> log.warn("Unknown message type, skipping: {}", data);
            }

        } catch (Exception e) {
            log.error("Error processing JSON: {}", data, e);
        }
    }

    @Transactional
    public void createTransaction(TransactionDto dto) {
        if (transactionRepository.existsById(dto.getTransactionId())) {
            log.info("Transaction {} already exists, skipping creation", dto.getTransactionId());
            return;
        }

        Transaction transaction = Transaction.builder()
                .transactionId(dto.getTransactionId())
                .timestamp(dto.getTimestamp())
                .senderAccount(dto.getSenderAccount())
                .receiverAccount(dto.getReceiverAccount())
                .amount(dto.getAmount())
                .transactionType(dto.getTransactionType())
                .merchantCategory(dto.getMerchantCategory())
                .location(dto.getLocation())
                .deviceUsed(dto.getDeviceUsed())
                .paymentChannel(dto.getPaymentChannel())
                .timeSinceLastTransaction(dto.getTimeSinceLastTransaction())
                .spendingDeviationScore(dto.getSpendingDeviationScore())
                .velocityScore(dto.getVelocityScore())
                .geoAnomalyScore(dto.getGeoAnomalyScore())
                .ipAddress(dto.getIpAddress())
                .deviceHash(dto.getDeviceHash())
                .isFraud(null)
                .mlServiceDetail(null)
                .rulesEngineDetail(null)
                .build();

        transactionRepository.save(transaction);
        log.info("Created transaction {}", transaction.getTransactionId());
        log.debug("Transaction details: {}", transaction);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void handleRulesEngine(ResponseDto dto) {
        Optional<Transaction> opt = transactionRepository.findById(dto.getId());
        if (opt.isEmpty()) {
            log.warn("Transaction {} not found for RulesEngine", dto.getId());
            return;
        }

        Transaction transaction = opt.get();
        transaction.setRulesEngineDetail(dto.getDescription());

        Boolean currentIsFraud = transaction.getIsFraud();
        boolean updatedIsFraud = (currentIsFraud == null ? true : currentIsFraud) && dto.getSuccess();
        transaction.setIsFraud(updatedIsFraud);

        transactionRepository.save(transaction);
        log.info("RulesEngine updated transaction {}", transaction.getTransactionId());
        log.debug("RulesEngine payload: {}", dto);
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void handleMLService(MLServiceResultDto dto) {
        Optional<Transaction> opt = transactionRepository.findById(UUID.fromString(dto.getTransactionId()));
        if (opt.isEmpty()) {
            log.warn("Transaction {} not found for MLService", dto.getTransactionId());
            return;
        }

        Transaction transaction = getTransaction(dto, opt);

        transactionRepository.save(transaction);
        log.info("MLService updated transaction {}", transaction.getTransactionId());
        log.debug("MLService payload: {}", dto);
    }

    private static Transaction getTransaction(MLServiceResultDto dto, Optional<Transaction> opt) {
        Transaction transaction = opt.get();

        String mlDetails = String.format(
                "{\"model_version\":\"%s\",\"fraud_probability\":%.6f,\"predicted_fraud\":%b}",
                dto.getModelVersion(), dto.getFraudProbability(), dto.isPredictedFraud()
        );
        transaction.setMlServiceDetail(mlDetails);

        Boolean currentIsFraud = transaction.getIsFraud();
        boolean updatedIsFraud = (currentIsFraud == null ? true : currentIsFraud) && dto.isPredictedFraud();
        transaction.setIsFraud(updatedIsFraud);
        return transaction;
    }
}
