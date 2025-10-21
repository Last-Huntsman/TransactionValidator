package ru.zyuzyukov.jsongeneratorservice.sheluder;


import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import ru.zyuzyukov.jsongeneratorservice.dto.TransactionDto;
import ru.zyuzyukov.jsongeneratorservice.generator.TransactionGenerator;
import ru.zyuzyukov.jsongeneratorservice.sender.TransactionSender;

@Component
@RequiredArgsConstructor
public class TransactionScheduler {

    private final TransactionGenerator generator;
    private final TransactionSender sender;

    // Каждые 5 секунд
    @Scheduled(fixedRate = 5000)
    public void sendTransaction() {
        TransactionDto tx = generator.generateTransaction();
        sender.send(tx);
        System.out.println("Sent transaction: " + tx.getTransactionId());
    }
}
