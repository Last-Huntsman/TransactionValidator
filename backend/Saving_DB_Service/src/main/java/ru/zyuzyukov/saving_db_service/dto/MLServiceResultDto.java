package ru.zyuzyukov.saving_db_service.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;

@Data
public class MLServiceResultDto {

    @JsonProperty("transaction_id")
    private String transactionId;

    @JsonProperty("predicted_fraud")
    private boolean predictedFraud;

    private String source;

    @JsonProperty("model_version")
    private String modelVersion;

    @JsonProperty("fraud_probability")
    private double fraudProbability;
    @JsonProperty("processing_timestamp")
    private String processingTimestamp;

}
