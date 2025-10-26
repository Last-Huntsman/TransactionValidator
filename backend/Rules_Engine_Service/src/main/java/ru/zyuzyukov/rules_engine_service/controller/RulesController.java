package ru.zyuzyukov.rules_engine_service.controller;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.Timer;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import ru.zyuzyukov.rules_engine_service.dto.RuleDto;
import ru.zyuzyukov.rules_engine_service.model.Rule;
import ru.zyuzyukov.rules_engine_service.repository.RuleRepository;

import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

@RestController
@RequestMapping("/api/rules-engine-service")
public class RulesController {

    private final RuleRepository repository;
    private final MeterRegistry registry;

    // Метрики для REST API
    private final Counter getAllCounter;
    private final Counter getByIdCounter;
    private final Counter createCounter;
    private final Counter updateCounter;
    private final Counter deleteCounter;

    private final Timer getAllTimer;
    private final Timer getByIdTimer;
    private final Timer createTimer;
    private final Timer updateTimer;
    private final Timer deleteTimer;

    public RulesController(RuleRepository repository, MeterRegistry registry) {
        this.repository = repository;
        this.registry = registry;

        // Инициализация счетчиков
        this.getAllCounter = Counter.builder("rules.getAll.count")
                .description("Количество вызовов getAll")
                .register(registry);

        this.getByIdCounter = Counter.builder("rules.getById.count")
                .description("Количество вызовов getById")
                .register(registry);

        this.createCounter = Counter.builder("rules.create.count")
                .description("Количество вызовов create")
                .register(registry);

        this.updateCounter = Counter.builder("rules.update.count")
                .description("Количество вызовов update")
                .register(registry);

        this.deleteCounter = Counter.builder("rules.delete.count")
                .description("Количество вызовов delete")
                .register(registry);

        // Инициализация таймеров
        this.getAllTimer = Timer.builder("rules.getAll.time")
                .description("Время вызова getAll")
                .register(registry);

        this.getByIdTimer = Timer.builder("rules.getById.time")
                .description("Время вызова getById")
                .register(registry);

        this.createTimer = Timer.builder("rules.create.time")
                .description("Время вызова create")
                .register(registry);

        this.updateTimer = Timer.builder("rules.update.time")
                .description("Время вызова update")
                .register(registry);

        this.deleteTimer = Timer.builder("rules.delete.time")
                .description("Время вызова delete")
                .register(registry);
    }

    @GetMapping
    public List<Rule> getAll() {
        return getAllTimer.record(() -> {
            List<Rule> result = repository.findAll();
            getAllCounter.increment();
            return result;
        });
    }

    @GetMapping("/{id}")
    public ResponseEntity<Rule> getById(@PathVariable UUID id) {
        return getByIdTimer.record(() -> {
            ResponseEntity<Rule> result = repository.findById(id)
                    .map(ResponseEntity::ok)
                    .orElse(ResponseEntity.notFound().build());
            getByIdCounter.increment();
            return result;
        });
    }

    @PostMapping
    public ResponseEntity<Rule> create(@Valid @RequestBody RuleDto dto) {
        return createTimer.record(() -> {
            Rule rule = new Rule();
            rule.setName(dto.getName());
            rule.setType(dto.getType());
            rule.setExpression(dto.getExpression());
            rule.setActive(dto.getActive());
            rule.setDescription(dto.getDescription());

            ResponseEntity<Rule> result = ResponseEntity.ok(repository.save(rule));
            createCounter.increment();
            return result;
        });
    }

    @PutMapping("/{id}")
    public ResponseEntity<Rule> update(@PathVariable UUID id, @Valid @RequestBody RuleDto dto) {
        return updateTimer.record(() -> {
            ResponseEntity<Rule> result = repository.findById(id)
                    .map(rule -> {
                        rule.setName(dto.getName());
                        rule.setType(dto.getType());
                        rule.setExpression(dto.getExpression());
                        rule.setActive(dto.getActive());
                        rule.setDescription(dto.getDescription());
                        return ResponseEntity.ok(repository.save(rule));
                    })
                    .orElse(ResponseEntity.notFound().build());
            updateCounter.increment();
            return result;
        });
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable UUID id) {
        return deleteTimer.record(() -> {
            ResponseEntity<Void> result;
            if (repository.existsById(id)) {
                repository.deleteById(id);
                result = ResponseEntity.noContent().build();
            } else {
                result = ResponseEntity.notFound().build();
            }
            deleteCounter.increment();
            return result;
        });
    }
}