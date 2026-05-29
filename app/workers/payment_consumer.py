import logging
from uuid import UUID

from faststream import FastStream

from app.infrastructure.message_broker.broker import (
    broker,
    payments_dlq_queue,
    payments_dlx_exchange,
    payments_exchange,
    payments_new_queue,
)
from app.utils.create_container import create_container
from app.utils.logger import configure_logging

configure_logging()

logger = logging.getLogger(__name__)

container = create_container()

app = FastStream(broker)


@broker.subscriber(
    queue=payments_new_queue,
    exchange=payments_exchange,
)
async def process_payment(message: dict) -> None:
    payment_id = UUID(message["payment_id"])

    logger.info("Processing payment_id=%s", payment_id)

    usecase = container.application.process_payment_usecase()
    await usecase(payment_id)

    logger.info("Payment processed payment_id=%s", payment_id)


@broker.subscriber(
    queue=payments_dlq_queue,
    exchange=payments_dlx_exchange,
)
async def process_failed_payment(message: dict) -> None:
    logger.error("Message moved to DLQ: %s", message)
