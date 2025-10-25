package ru.zyuzyukov.saving_db_service.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.OffsetDateTime;
import java.util.UUID;

@Entity
@Table(name = "transactions")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class Transaction {

    @Id
    @Column(name = "transaction_id", nullable = false, unique = true)
    private UUID transactionId;

    @Column(nullable = false)
    private OffsetDateTime timestamp;

    @Column(name = "sender_account", nullable = false)
    private String senderAccount;

    @Column(name = "receiver_account", nullable = false)
    private String receiverAccount;

    @Column(nullable = false)
    private Double amount;

    @Column(name = "transaction_type", nullable = false)
    private String transactionType;

    @Column(name = "merchant_category", nullable = false)
    private String merchantCategory;

    @Column(nullable = false)
    private String location;

    @Column(name = "device_used", nullable = false)
    private String deviceUsed;

    @Column(name = "payment_channel", nullable = false)
    private String paymentChannel;

    @Column(name = "time_since_last_transaction")
    private Double timeSinceLastTransaction;

    @Column(name = "spending_deviation_score", nullable = false)
    private Double spendingDeviationScore;

    @Column(name = "velocity_score", nullable = false)
    private Double velocityScore;

    @Column(name = "geo_anomaly_score", nullable = false)
    private Double geoAnomalyScore;

    @Column(name = "ip_address", nullable = false)
    private String ipAddress;

    @Column(name = "device_hash", nullable = false)
    private String deviceHash;

    @Column(name = "is_fraud")
    private Boolean isFraud;

    @Column(name = "ml_service_detail")
    private String mlServiceDetail;

    @Column(name = "rules_engine_detail")
    private String rulesEngineDetail;
}
