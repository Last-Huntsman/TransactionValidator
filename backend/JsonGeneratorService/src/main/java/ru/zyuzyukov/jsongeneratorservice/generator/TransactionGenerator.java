package ru.zyuzyukov.jsongeneratorservice.generator;



import org.springframework.stereotype.Component;
import ru.zyuzyukov.jsongeneratorservice.dto.TransactionDto;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.util.Random;
import java.util.UUID;

@Component
public class TransactionGenerator {

    private final Random random = new Random();

    public TransactionDto generateTransaction() {
        TransactionDto tx = new TransactionDto();
        tx.setTransactionId(UUID.randomUUID());
        tx.setTimestamp(OffsetDateTime.now());
        tx.setSenderAccount("acc_" + (1000 + random.nextInt(1000)));
        tx.setReceiverAccount("acc_" + (2000 + random.nextInt(1000)));
        tx.setAmount(BigDecimal.valueOf(1 + random.nextDouble() * 20000).setScale(2, BigDecimal.ROUND_HALF_UP));
        tx.setTransactionType(randomChoice("payment", "transfer", "deposit", "withdrawal"));
        tx.setMerchantCategory(randomChoice("entertainment","grocery","online","other","restaurant","retail","travel","utilities"));
        tx.setLocation(randomChoice("Berlin","Dubai","London","New York","Singapore","Sydney","Tokyo","Toronto"));
        tx.setDeviceUsed(randomChoice("atm","mobile","pos","web"));
        tx.setPaymentChannel(randomChoice("ACH","UPI","card","wire_transfer"));
        tx.setTimeSinceLastTransaction(10 + random.nextDouble() * 86400);
        tx.setSpendingDeviationScore(random.nextDouble());
        tx.setVelocityScore(random.nextDouble());
        tx.setGeoAnomalyScore(random.nextDouble());
        tx.setIpAddress("192.168.1." + (1 + random.nextInt(254)));
        tx.setDeviceHash("device_hash_" + UUID.randomUUID().toString().replace("-", ""));
        return tx;
    }

    private String randomChoice(String... options) {
        return options[random.nextInt(options.length)];
    }
}
