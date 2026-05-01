from flask.cli import load_dotenv
import pika, json, os

load_dotenv()

# RabbitMQ settings
RABBITMQ_URL = os.getenv("RMQ_URI")
QUEUE_NAME = os.getenv("DEPOSIT_TOPIC", "deposit_queue")

# Connect to RabbitMQ
params = pika.URLParameters(RABBITMQ_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# Ensure queue exists
channel.queue_declare(queue=QUEUE_NAME, durable=True)

# Example Deposit notification message
message = {
    "amount": 100.0,
    "receiver_email": "cs302groupbuy@gmail.com",
    "receiver_name": "Alice",
    "product_name": "apple"
}

# Publish message to the deposit queue
channel.basic_publish(
    exchange="",
    routing_key=QUEUE_NAME,
    body=json.dumps(message),
    properties=pika.BasicProperties(
        delivery_mode=2,  # message persistence
    ),
)

print(f" [x] Sent deposit message: {message}")

connection.close()
