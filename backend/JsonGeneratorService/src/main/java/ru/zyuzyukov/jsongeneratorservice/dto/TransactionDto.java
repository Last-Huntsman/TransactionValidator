package ru.zyuzyukov.jsongeneratorservice.dto;

import jakarta.validation.constraints.*;
import lombok.Data;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.UUID;

@Data
public class TransactionDto {
    @NotNull
    private UUID transactionId;

    @NotNull
    private OffsetDateTime timestamp;

    @NotBlank
    private String senderAccount;

    @NotBlank
    private String receiverAccount;

    @NotNull
    @DecimalMin("0.01")
    private BigDecimal amount;

    @NotBlank
    private String transactionType;

    @NotBlank
    private String merchantCategory;

    @NotBlank
    private String location;

    @NotBlank
    private String deviceUsed;

    @NotBlank
    private String paymentChannel;

    @NotNull
    @Positive
    private Double timeSinceLastTransaction;

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double spendingDeviationScore;

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double velocityScore;

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    private Double geoAnomalyScore;

    @NotBlank
    private String ipAddress;

    @NotBlank
    private String deviceHash;
}

