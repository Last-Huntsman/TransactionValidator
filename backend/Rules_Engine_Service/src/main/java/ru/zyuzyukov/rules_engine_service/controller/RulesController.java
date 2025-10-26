package ru.zyuzyukov.rules_engine_service.controller;

import io.micrometer.core.annotation.Counted;
import io.micrometer.core.annotation.Timed;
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


    @Timed(value = "rules.getAll.time", description = "Время вызова getAll")
    @Counted(value = "rules.getAll.count", description = "Количество вызовов getAll")
    @GetMapping
    public List<Rule> getAll() {
        return repository.findAll();
    }

    @Timed(value = "rules.getById.time", description = "Время вызова getById")
    @Counted(value = "rules.getById.count", description = "Количество вызовов getById")
    @GetMapping("/{id}")
    public ResponseEntity<Rule> getById(@PathVariable UUID id) {
        return repository.findById(id).map(ResponseEntity::ok).orElse(ResponseEntity.notFound().build());
    }

    @Timed(value = "rules.create.time", description = "Время вызова create")
    @Counted(value = "rules.create.count", description = "Количество вызовов create")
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

    @Timed(value = "rules.update.time", description = "Время вызова update")
    @Counted(value = "rules.update.count", description = "Количество вызовов update")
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

    @Timed(value = "rules.delete.time", description = "Время вызова delete")
    @Counted(value = "rules.delete.count", description = "Количество вызовов delete")
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable UUID id) {
        if (repository.existsById(id)) {
            repository.deleteById(id);
            return ResponseEntity.noContent().build();
        }
        return ResponseEntity.notFound().build();
    }
}
