package ru.zyuzyukov.saving_db_service.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

import java.time.OffsetDateTime;
import java.util.UUID;

@Data
public class TransactionDto {

    @NotNull
    @JsonProperty("transaction_id")
    private UUID transactionId;

    @NotNull
    private OffsetDateTime timestamp;

    @NotBlank
    @JsonProperty("sender_account")
    private String senderAccount;

    @NotBlank
    @JsonProperty("receiver_account")
    private String receiverAccount;

    @NotNull
    @DecimalMin("0.01")
    private Double amount;

    @NotBlank
    @JsonProperty("transaction_type")
    private String transactionType;

    @NotBlank
    @JsonProperty("merchant_category")
    private String merchantCategory;

    @NotBlank
    private String location;

    @NotBlank
    @JsonProperty("device_used")
    private String deviceUsed;

    @NotBlank
    @JsonProperty("payment_channel")
    private String paymentChannel;

    @JsonProperty("time_since_last_transaction")
    private Double timeSinceLastTransaction; // может быть null

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    @JsonProperty("spending_deviation_score")
    private Double spendingDeviationScore;

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    @JsonProperty("velocity_score")
    private Double velocityScore;

    @NotNull
    @DecimalMin("0.0")
    @DecimalMax("1.0")
    @JsonProperty("geo_anomaly_score")
    private Double geoAnomalyScore;

    @NotBlank
    @JsonProperty("ip_address")
    private String ipAddress;

    @NotBlank
    @JsonProperty("device_hash")
    private String deviceHash;
    @JsonProperty("is_fraud")
    private Boolean isFraud;

    @JsonProperty("ml_service_detail")
    private String mlServiceDetail;

    @JsonProperty("rules_engine_detail")
    private String rulesEngineDetail;

}
