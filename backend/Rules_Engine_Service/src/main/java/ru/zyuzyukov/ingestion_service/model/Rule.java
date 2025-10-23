package ru.zyuzyukov.ingestion_service.model;

import jakarta.persistence.*;
import lombok.Data;
import ru.zyuzyukov.ingestion_service.model.RuleType;

import java.util.UUID;

@Entity
@Table(name = "rules")
@Data
public class Rule {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private UUID id;

    private String name;

    @Enumerated(EnumType.STRING)
    private RuleType type;

    @Column(length = 2000)
    private String expression;

    private Boolean active;
    private String description;
}
