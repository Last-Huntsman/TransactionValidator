package ru.zyuzyukov.ingestion_service.dto;


import lombok.Data;
import ru.zyuzyukov.ingestion_service.model.RuleType;

import java.util.UUID;

@Data
public class RuleDto {
    private UUID id;
    private String name;
    private RuleType type;
    private String expression;
    private Boolean active = true;
    private String description;
}
