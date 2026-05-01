from flask.cli import load_dotenv
import pika, json, os

load_dotenv()

RABBITMQ_URL = os.getenv("RMQ_URI")
QUEUE_NAME = os.getenv("DELIVERY_FAIL_TOPIC", "delivery_fail_queue")

params = pika.URLParameters(RABBITMQ_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()
channel.queue_declare(queue=QUEUE_NAME, durable=True)

message = {
    "refund_amount": 100.0,
    "receiver_email": "cs302groupbuy@gmail.com",
    "receiver_name": "Alice",
    "product_name": "apple"
}

channel.basic_publish(exchange="", routing_key=QUEUE_NAME, body=json.dumps(message))
print(f" [x] Sent delivery fail message: {message}")
connection.close()
