package ru.zyuzyukov.saving_db_service.dto;

import lombok.Data;

import java.util.UUID;

@Data
public class ResponseDto {
    UUID id;
    Boolean success;
    String nameService;
    String description;
}
