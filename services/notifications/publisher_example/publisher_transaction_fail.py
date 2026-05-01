from flask.cli import load_dotenv
import pika, json, os

load_dotenv()

# RabbitMQ config
RABBITMQ_URL = os.getenv("RMQ_URI")
QUEUE_NAME = os.getenv("TRANSACTION_FAIL_TOPIC", "transaction_fail_queue")

# Setup connection
params = pika.URLParameters(RABBITMQ_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# Declare queue (must match durable config in Go service)
channel.queue_declare(queue=QUEUE_NAME, durable=True)

# Example transaction fail message
message = {
    "receiver_email": "cs302groupbuy@gmail.com",
    "receiver_name": "Alice",
    "product_name": "Wireless Headphones",
    "amount": 120.00
}

# Publish message
channel.basic_publish(
    exchange="",
    routing_key=QUEUE_NAME,
    body=json.dumps(message),
    properties=pika.BasicProperties(delivery_mode=2)
)

print(f" [x] Sent transaction fail message: {message}")

connection.close()
