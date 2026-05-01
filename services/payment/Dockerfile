# payment-service/Dockerfile

# Stage 1: Build the JAR
FROM maven:3.9.4-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
COPY config ./config
RUN mvn clean package -DskipTests

# Stage 2: Run the JAR
FROM eclipse-temurin:17-jdk
WORKDIR /app

# Install cloudflared for local tunneling
RUN apt-get update && apt-get install -y curl && \
    curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /usr/local/bin/cloudflared && \
    chmod +x /usr/local/bin/cloudflared

COPY --from=build /app/target/*.jar app.jar
COPY run-with-webhook.sh ./run-with-webhook.sh
RUN sed -i 's/\r$//' run-with-webhook.sh && chmod +x run-with-webhook.sh

EXPOSE 8083 9091

# Default environment variables (override via docker-compose)
ENV APP_ENV=prod
ENV PORT=8083
ENV ESCROW_BASE_URL=https://api.escrow-sandbox.com
ENV ESCROW_WEBHOOK_SUFFIX=webhook/escrow
ENV DEPLOYED_BASE_URL=https://api.yourdomain.com

ENTRYPOINT ["./run-with-webhook.sh"]