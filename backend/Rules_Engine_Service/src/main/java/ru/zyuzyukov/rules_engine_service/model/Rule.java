package ru.zyuzyukov.rules_engine_service.model;

import jakarta.persistence.*;
import lombok.Data;

import java.util.UUID;

@Entity
@Table(name = "rules")
@Data
public class Rule {
    @Id
    @GeneratedValue
    private UUID id;

    private String name;

    @Enumerated(EnumType.STRING)
    private RuleType type;

    @Column(length = 2000)
    private String expression;

    private Boolean active;
    private String description;
}
