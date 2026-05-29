from aio_pika import ExchangeType
from faststream.rabbit import RabbitBroker, RabbitExchange, RabbitQueue

from app.config import settings

PAYMENTS_EXCHANGE_NAME = "payments"
PAYMENTS_NEW_QUEUE_NAME = "payments.new"

PAYMENTS_DLX_EXCHANGE_NAME = "payments.dlx"
PAYMENTS_DLQ_QUEUE_NAME = "payments.dlq"

broker = RabbitBroker(settings.rabbitmq_url)

payments_exchange = RabbitExchange(
    name=PAYMENTS_EXCHANGE_NAME,
    type=ExchangeType.DIRECT,
    durable=True,
)

payments_dlx_exchange = RabbitExchange(
    name=PAYMENTS_DLX_EXCHANGE_NAME,
    type=ExchangeType.DIRECT,
    durable=True,
)

payments_new_queue = RabbitQueue(
    name=PAYMENTS_NEW_QUEUE_NAME,
    durable=True,
    routing_key=PAYMENTS_NEW_QUEUE_NAME,
    arguments={
        "x-dead-letter-exchange": PAYMENTS_DLX_EXCHANGE_NAME,
        "x-dead-letter-routing-key": PAYMENTS_DLQ_QUEUE_NAME,
    },
)

payments_dlq_queue = RabbitQueue(
    name=PAYMENTS_DLQ_QUEUE_NAME,
    durable=True,
    routing_key=PAYMENTS_DLQ_QUEUE_NAME,
)
