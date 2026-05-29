from dependency_injector import containers, providers
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings
from app.infrastructure.message_broker.rabbit_consumer import RabbitConsumerService
from app.infrastructure.message_broker.rabbit_producer import RabbitProducerService
from app.infrastructure.uow import UnitOfWork


class InfrastructureContainer(containers.DeclarativeContainer):
    """Контейнер с зависимостями из infrastructure"""

    engine = providers.Singleton[AsyncEngine](
        create_async_engine,
        settings.get_db_string,
        echo=False,
        pool_pre_ping=True,
    )

    session_factory = providers.Singleton(
        async_sessionmaker,
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    unit_of_work = providers.Factory(
        UnitOfWork,
        session_factory=session_factory,
    )

    rabbit_producer = providers.Singleton(RabbitProducerService)
    rabbit_consumer = providers.Singleton(RabbitConsumerService)
