# 💳 Payment Microservice

The **Payment Microservice** handles all payment-related logic for the system.  
It communicates with **Escrow.com** via REST APIs, exposes **gRPC endpoints** for internal microservices, and publishes events to **RabbitMQ** for asynchronous communication.  
It also receives payment status updates through **webhooks** from Escrow.

---

## 🧩 Tech Stack

- **Java 17**
- **Spring Boot 3.5.6**
- **Maven**
- **RabbitMQ** (for communicates with notification service)
- **gRPC** (for communication with other microservices)
- **REST API** (for communication with Escrow.com)
- **Cloudflare Tunnel** (optional, for exposing localhost to Escrow.com webhook callbacks)
- **Docker**
- **PostgreSQL** (using [Neon Database](https://neon.tech))


---

## ⚙️ Project Structure

```
payment/
├── src/
│ ├── main/
│ │ ├── java/com/gb/payment/
│ │ ├── proto/ # gRPC proto definitions
│ │ ├── resources/
│ ├── test/
├── pom.xml
├── Dockerfile
├── run-with-webhook.sh
└── README.md
```
---
## **⚠️ Prerequisites**
- Run Rabbit MQ in notification service
```bash
cd notifications
docker compose up --build

```

## **🚀 Running the Service Locally**

### **1️⃣ Without Tunnel (Local Testing Only)**

This runs the service directly on your local machine — suitable for local development and internal API testing.

```bash
cd payment
mvn spring-boot:run

```
Your service should start on: http://localhost:8083

### **2️⃣ With Cloudflare Tunnel (Expose Localhost)**

If you need Escrow.com Sandbox or another external service to reach your local server (e.g., for webhooks):

```bash
cd payment
./run-with-webhook.sh
```

This will generate the following:
* local URL : https://localhost:8083 
* public URL: https://your-tunnel-id.trycloudflare.com

The registered webhook will be: https://your-tunnel-id.trycloudflare.com/webhook/escrow

---

## **🐳 Running with Docker**

### Build and Run

```bash
# Step 1: Build Docker image
docker build --no-cache -t payment-service .

# Step 2: Run container

### For Docker network (override the env var)
docker run --name payment-service \
  --network notifications_default \
  -p 8083:8083 -p 9091:9091 \
  -e RABBITMQ_HOST=rabbitmq \
  --env-file .env \
  payment-service

### Or for specific container name
docker run --name payment-service \
  --network notifications_default \
  -p 8083:8083 -p 9091:9091 \
  -e RABBITMQ_HOST=notifications_rabbitmq_1 \
  --env-file .env \
  payment-service
```
### Delete container
```bash
docker rm -f payment-service
```