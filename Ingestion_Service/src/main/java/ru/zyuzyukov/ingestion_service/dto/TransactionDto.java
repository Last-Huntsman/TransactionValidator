package ru.zyuzyukov.ingestion_service.dto;

import jakarta.validation.constraints.*;
import lombok.Data;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;

/**
 * DTO для представления транзакции, соответствующей структуре generate_transaction().
 * Используется для получения JSON-запросов и их валидации перед отправкой в Kafka.
 */
@Data
public class TransactionDto {

    /** Уникальный идентификатор транзакции */
    @NotNull
    private UUID transactionId;

    /** Временная метка (UTC, формат ISO-8601) */
    @NotNull
    private OffsetDateTime timestamp;

    /** Счёт отправителя */
    @NotBlank
    private String senderAccount;

    /** Счёт получателя */
    @NotBlank
    private String receiverAccount;

    /** Сумма транзакции */
    @NotNull
    @DecimalMin(value = "0.01", message = "Amount must be greater than 0")
    private BigDecimal amount;

    /** Тип транзакции: payment, transfer, deposit, withdrawal */
    @NotBlank
    private String transactionType;

    /** Категория торговца: grocery, retail, travel и т.д. */
    @NotBlank
    private String merchantCategory;

    /** Локация: город проведения транзакции */
    @NotBlank
    private String location;

    /** Используемое устройство: atm, mobile, pos, web */
    @NotBlank
    private String deviceUsed;

    /** Канал оплаты: ACH, UPI, card, wire_transfer */
    @NotBlank
    private String paymentChannel;

    /** Время с последней транзакции в секундах */
    @NotNull
    @Positive
    private Double timeSinceLastTransaction;

    /** Отклонение трат от привычного поведения (0.0–1.0) */
    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double spendingDeviationScore;

    /** Оценка скорости проведения транзакций (0.0–1.0) */
    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double velocityScore;

    /** Геоаномалия (0.0–1.0) */
    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double geoAnomalyScore;

    /** IP-адрес устройства */
    @NotBlank
    @Pattern(
            regexp = "^(?:[0-9]{1,3}\\.){3}[0-9]{1,3}$",
            message = "Invalid IP address format"
    )
    private String ipAddress;

    /** Уникальный хэш устройства */
    @NotBlank
    private String deviceHash;
}
