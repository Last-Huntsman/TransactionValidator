package ru.zyuzyukov.rules_engine_service.model;


public enum RuleType {
    THRESHOLD,   // например: amount > 100000
    PATTERN,     // например: series of small txs in short time
    COMPOSITE    // например: (amount > 50000) and (timestamp.hour < 6)
}
