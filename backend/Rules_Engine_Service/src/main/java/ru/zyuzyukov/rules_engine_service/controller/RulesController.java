package ru.zyuzyukov.rules_engine_service.controller;

import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import ru.zyuzyukov.rules_engine_service.dto.RuleDto;
import ru.zyuzyukov.rules_engine_service.model.Rule;
import ru.zyuzyukov.rules_engine_service.repository.RuleRepository;

import java.util.List;
import java.util.UUID;

@RestController
@RequestMapping("/api/rules-engine-service")
@RequiredArgsConstructor
public class RulesController {

    private final RuleRepository repository;

    @PostMapping
    public ResponseEntity<Rule> create(@Valid @RequestBody RuleDto dto) {
        Rule rule = new Rule();
        rule.setName(dto.getName());
        rule.setType(dto.getType());
        rule.setExpression(dto.getExpression());
        rule.setActive(dto.getActive());
        rule.setDescription(dto.getDescription());
        return ResponseEntity.ok(repository.save(rule));
    }

    @PutMapping("/{id}")
    public ResponseEntity<Rule> update(@PathVariable UUID id, @Valid @RequestBody RuleDto dto) {
        return repository.findById(id)
                .map(rule -> {
                    rule.setName(dto.getName());
                    rule.setType(dto.getType());
                    rule.setExpression(dto.getExpression());
                    rule.setActive(dto.getActive());
                    rule.setDescription(dto.getDescription());
                    return ResponseEntity.ok(repository.save(rule));
                })
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping
    public List<Rule> getAll() {
        return repository.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Rule> getById(@PathVariable UUID id) {
        return repository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable UUID id) {
        if (repository.existsById(id)) {
            repository.deleteById(id);
            return ResponseEntity.noContent().build();
        }
        return ResponseEntity.notFound().build();
    }
}
