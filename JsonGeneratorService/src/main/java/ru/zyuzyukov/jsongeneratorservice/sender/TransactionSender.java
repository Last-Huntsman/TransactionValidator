package ru.zyuzyukov.jsongeneratorservice.sender;


import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import ru.zyuzyukov.jsongeneratorservice.dto.TransactionDto;

@Service
@RequiredArgsConstructor
public class TransactionSender {

    private final RestTemplate restTemplate;

    private final String TARGET_URL = "http://localhost:8080/api/injection-service"; // поменяй на свой URL

    public void send(TransactionDto transaction) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<TransactionDto> request = new HttpEntity<>(transaction, headers);

        restTemplate.postForEntity(TARGET_URL, request, String.class);
    }
}
