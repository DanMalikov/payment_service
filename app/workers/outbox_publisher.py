import asyncio
import logging

from app.config import settings
from app.utils.create_container import create_container
from app.utils.logger import configure_logging

logger = logging.getLogger(__name__)


async def start_rabbit_with_retry(rabbit_producer, max_attempts: int = 30) -> None:
    for attempt in range(1, max_attempts + 1):
        try:
            await rabbit_producer.start()
            logger.info("Connected to RabbitMQ")
            return
        except Exception:
            logger.exception(
                "RabbitMQ is not ready yet. Attempt %s/%s",
                attempt,
                max_attempts,
            )
            await asyncio.sleep(2)

    raise RuntimeError("Could not connect to RabbitMQ")


async def main() -> None:
    configure_logging()

    container = create_container()

    rabbit_producer = container.infrastructure.rabbit_producer()
    process_outbox_events = container.application.process_outbox_events_usecase()

    await start_rabbit_with_retry(rabbit_producer)

    logger.info("Outbox publisher started")

    try:
        while True:
            await process_outbox_events()
            await asyncio.sleep(settings.outbox_poll_interval_seconds)
    finally:
        await rabbit_producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
