# Notifications Service

This service handles **email notifications** for the Group Buy platform.  
It consumes messages from RabbitMQ queues and sends emails to buyers for different scenarios (deposit, leave group, delivery success/failure, transaction failure).

---

## Features
Consumes events from RabbitMQ queues:

- **Deposit Received** → "We’ve received your deposit..."
- **Leave Group** → "You left the group, 50% refunded..."
- **Delivery Success** → "Delivery confirmed, payment released..."
- **Delivery Fail** → "Delivery failed, full refund processed..."
- **Transaction Fail** → "Transaction failed, please try again..."

Additional features:
- Sends styled **HTML email templates** for each scenario.
- Uses Gmail SMTP (or any SMTP provider) with **App Passwords**.
- Configurable via `.env` file.

---

## Project Structure

```
.
├── src/
│   ├── configs/              # AppConfig loads environment variables
│   ├── internal/
│   │   ├── connection/       # RabbitMQ connection + consumer
│   │   │   └── handlers/     # Handlers for each queue
│   │   ├── dto/              # JSON mappers
│   │   ├── domain/           # Notification models
│   │   └── service/          # Business logic (calls Emailer)
│   ├── pkg/                  # Emailer (SMTP send)
│   └── templates/            # HTML email templates
├── main.go                   # Entrypoint
├── Dockerfile
├── docker-compose.yaml
├── .env.example              # Example environment variables
└── README.md
```

---

## Requirements
- Go 1.20+
- RabbitMQ (via Docker or cloud instance)
- Gmail App Password (or another SMTP provider)

---

## Setup

### 1. Create .env
```
cp .env.example .env
```

Update with your values. For Gmail, you must use an App Password (not your normal password).

### 2. Run RabbitMQ + Notifications via Docker Compose
```
docker compose up --build
```
This starts:
- RabbitMQ (5672 for messaging, 15672 for mgmt UI)
- Notifications service

To view RabbitMQ in your browser:
- Open http://localhost:15672
- Login with the default credentials:
    - Username: guest
    - Password: guest

---

## Testing with Publishers

Each scenario has a sample publisher (Python).

Example: **Deposit Received**
```
python publisher_example/publisher_deposit.py
```
If SMTP is set correctly, you should receive styled emails in your inbox.