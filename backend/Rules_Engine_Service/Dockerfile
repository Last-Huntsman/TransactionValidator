# ====== Этап 1: сборка приложения ======
FROM eclipse-temurin:21-jdk-alpine AS builder

WORKDIR /app

# Устанавливаем Maven и зависимости для сборки
RUN apk add --no-cache maven

# Копируем pom.xml и скачиваем зависимости (кэшируем слой)
COPY pom.xml ./
RUN mvn dependency:go-offline

# Копируем исходный код
COPY src ./src

# Собираем jar-файл (без тестов)
RUN mvn clean package -DskipTests


# ====== Этап 2: минимальный образ для запуска ======
FROM eclipse-temurin:21-jre-alpine

WORKDIR /app

# Добавляем netcat (для healthcheck)
RUN apk add --no-cache netcat-openbsd

# Копируем только готовый jar из предыдущего этапа
COPY --from=builder /app/target/rules_engine_service-0.0.1-SNAPSHOT.jar ./app.jar

EXPOSE 8083

# Запуск приложения
CMD ["java", "-jar", "app.jar"]
