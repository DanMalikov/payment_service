import logging

from app.config import settings
from app.infrastructure.message_broker.rabbit_producer import RabbitProducerService
from app.infrastructure.uow import UnitOfWork

logger = logging.getLogger(__name__)


class ProcessOutboxEventsUseCase:
    """Публикует новые события outbox в RabbitMQ."""

    def __init__(self, uow: UnitOfWork, rabbit_producer: RabbitProducerService):
        self._uow = uow
        self._rabbit_producer = rabbit_producer

    async def __call__(self) -> int:
        published_count = 0

        async with self._uow() as uow:
            events = await uow.outbox.get_new_events(limit=settings.outbox_batch_size)

            for event in events:
                try:
                    await self._rabbit_producer.publish_payment_created(event.payload)
                    await uow.outbox.mark_as_published(event.id)
                    published_count += 1
                except Exception:
                    logger.exception(
                        "Не удалось опубликовать outbox-событие id=%s", event.id
                    )
                    if event.attempts + 1 >= settings.consumer_max_attempts:
                        await uow.outbox.mark_as_failed(event.id)
                    else:
                        await uow.outbox.increment_attempts(event.id)

            await uow.commit()

        if published_count:
            logger.info("Опубликовано outbox-событий: %s", published_count)
        return published_count
