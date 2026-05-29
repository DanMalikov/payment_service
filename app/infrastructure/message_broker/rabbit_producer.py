from app.infrastructure.message_broker.broker import (
    PAYMENTS_NEW_QUEUE_NAME,
    broker,
    payments_exchange,
)


class RabbitProducerService:
    async def start(self) -> None:
        await broker.start()

    async def stop(self) -> None:
        await broker.close()

    async def publish_payment_created(self, payload: dict) -> None:
        await broker.publish(
            message=payload,
            exchange=payments_exchange,
            routing_key=PAYMENTS_NEW_QUEUE_NAME,
        )
