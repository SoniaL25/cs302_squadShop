import os

# Web
PORT = int(os.getenv("PORT", 8085))  # this one need change?

# Database
# DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./delivery.db")
# Database: switch default to Postgres driver; still overridable by env
# Local docker-compose example: postgresql+asyncpg://postgres:postgres@delivery-postgres:5432/deliverydb
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/deliverydb",
)


# Payment
PAYMENT_GRPC_ADDR = os.getenv("PAYMENT_GRPC_ADDR", "localhost:50051")

# RabbitMQ
AMQP_URL = os.getenv("AMQP_URL", "amqp://guest:guest@localhost:5672/")
EVENT_EXCHANGE = os.getenv("EVENT_EXCHANGE", "events")  # topic exchange

# Business rules
CONFIRMATION_WINDOW_SECONDS = int(os.getenv("CONFIRM_WINDOW", 7 * 24 * 3600))  # 7 days
TIMER_SWEEP_INTERVAL_SECONDS = int(
    os.getenv("TIMER_SWEEP", 30)
)  # how often to check for timeout
