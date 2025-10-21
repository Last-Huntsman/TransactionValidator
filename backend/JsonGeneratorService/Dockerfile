# ====== Этап 1: сборка приложения ======
FROM eclipse-temurin:21-jdk-alpine AS builder

WORKDIR /app

# Устанавливаем Maven и скачиваем зависимости
RUN apk add --no-cache maven

# Копируем pom.xml и скачиваем зависимости (кэшируем слой)
COPY pom.xml ./
RUN mvn dependency:go-offline

# Копируем исходники и собираем jar
COPY src ./src
RUN mvn clean package -DskipTests

# ====== Этап 2: минимальный образ для запуска ======
FROM eclipse-temurin:21-jre-alpine

WORKDIR /app

# Добавляем netcat (для healthcheck, если нужно)
RUN apk add --no-cache netcat-openbsd

# Копируем только готовый jar из builder этапа
COPY --from=builder /app/target/json_generator_service-0.0.1-SNAPSHOT.jar ./app.jar

# Открываем порт приложения
EXPOSE 8081

# Запуск приложения
CMD ["java", "-jar", "app.jar"]
