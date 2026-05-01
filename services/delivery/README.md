# 🚚 Delivery Microservice

## Description
The **Delivery Service** handles all delivery-related operations within the GroupBuy platform.  
It receives finalized orders from the **GroupBuy Service** via **gRPC**, creates delivery records for each participant, and allows buyers to confirm or fail their deliveries through a **FastAPI REST API**.  

Once a majority confirms or fails (or after 7 days), the service automatically finalizes the delivery and sends a **gRPC callback** back to GroupBuy.

---

## Features
- **FastAPI** REST endpoints for delivery and buyer decisions  
- **gRPC server** for receiving new deliveries from GroupBuy  
- **gRPC client** for sending delivery results back to GroupBuy  
- **SQLite (local)** or **MySQL/RDS (production)** database  
- **Async SQLAlchemy ORM** for non-blocking DB access  
- **Automatic confirmation timer** (finalizes orders after 7 days)  
- **Makefile** for quick setup and development  
- **Docker-ready** for deployment to ECS or EC2  

---

## Installation

### Prerequisites
- Python 3.10+
- pip
- virtualenv
- RabbitMQ (optional, for events)
- SQLite (default) or any compatible DB
- Make (for build automation)

---

### 1️⃣ Clone and set up environment
```bash
git clone https://gitlab.com/cs302-2025/g4-team7/services/delivery.git
cd delivery
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

### 2️⃣ Create environment file
Create `.env` inside `app/`:

```bash
# Web
PORT=8085

# Database (local SQLite)
DATABASE_URL=sqlite+aiosqlite:///./delivery.db

# RabbitMQ (optional)
AMQP_URL=amqp://guest:guest@localhost:5672/
EVENT_EXCHANGE=events

# Business rules
CONFIRM_WINDOW=604800   # 7 days
TIMER_SWEEP=30

# GroupBuy gRPC address
GROUPBUY_GRPC_ADDR=localhost:50051
```

---

### 3️⃣ Generate gRPC stubs
If you’ve modified `.proto` files:

```bash
make proto
```

---

## Usage

### Run locally
```bash
make run
```
or directly:
```bash
python3 -m app.main
```

Once running:
- FastAPI docs → [http://127.0.0.1:8085/docs](http://127.0.0.1:8085/docs)
- gRPC server → `localhost:50052`

You should see logs like:
```
[gRPC] DeliveryService listening on [::]:50052
[Timer] Auto-decision loop started
Uvicorn running on http://0.0.0.0:8085
```

---

## Testing

### Test the gRPC connection manually
Run mock GroupBuy:
```bash
python3 -m tools.mock_groupbuy_server
```

Then in another terminal:
```bash
python3
>>> import asyncio
>>> from app.grpc_client import notify_groupbuy_status
>>> asyncio.run(notify_groupbuy_status(12345, refund=False))
[gRPC → GroupBuy] 12345 → ok
True
```

---

## Environment Variables Summary
| Variable | Description | Example |
|-----------|-------------|----------|
| PORT | HTTP port for FastAPI | 8085 |
| DATABASE_URL | DB connection string | sqlite+aiosqlite:///./delivery.db |
| AMQP_URL | RabbitMQ broker | amqp://guest:guest@localhost:5672/ |
| EVENT_EXCHANGE | RabbitMQ exchange | events |
| CONFIRM_WINDOW | Confirmation period in seconds | 604800 |
| TIMER_SWEEP | Background loop interval | 30 |
| GROUPBUY_GRPC_ADDR | GroupBuy gRPC server | localhost:50051 |

---

## Docker Deployment

### Build and run
```bash
docker build -t delivery-service .
docker run -d --name delivery   -p 8085:8085 -p 50052:50052   --env-file app/.env   delivery-service
```

Then visit [http://127.0.0.1:8085/docs](http://127.0.0.1:8085/docs).

---

## GitLab CI/CD
When deployed, the service can automatically build and push to ECS via GitLab CI:

```yaml
build-delivery:
  stage: build
  script:
    - docker build -t $CI_REGISTRY_IMAGE/delivery:$CI_COMMIT_SHORT_SHA .
    - docker push $CI_REGISTRY_IMAGE/delivery:$CI_COMMIT_SHORT_SHA
  only:
    - main
```

---

## Support
If you encounter issues, open an issue in the GitLab repository or contact your CS302 Group 7 team members.

---

## Authors and Acknowledgment
Developed by **CS302 Group 7**  
Contributors: Shyann Lim, Ben, Yuting, JJ, Jinjun, Sonia  

---

## License
This project is for **educational purposes** under the Singapore Management University CS302 course.
