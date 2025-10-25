package ru.zyuzyukov.saving_db_service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class SavingDbServiceApplication {

	public static void main(String[] args) {
		SpringApplication.run(SavingDbServiceApplication.class, args);
	}
	@Bean
	public ObjectMapper objectMapper() {
		ObjectMapper mapper = new ObjectMapper();
		// подключаем модуль для Java 8 даты/времени
		mapper.registerModule(new JavaTimeModule());
		return mapper;
	}
}
