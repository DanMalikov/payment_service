from dependency_injector import containers, providers

from app.application.use_cases.create_payment_usecase import CreatePaymentUseCase
from app.application.use_cases.get_payment_usecase import GetPaymentUseCase
from app.application.use_cases.process_outbox_event_usecase import (
    ProcessOutboxEventsUseCase,
)
from app.application.use_cases.process_payment_usecase import ProcessPaymentUseCase


class ApplicationContainer(containers.DeclarativeContainer):
    """Контейнер с зависисомтями из application"""

    infrastructure = providers.DependenciesContainer()
    config = providers.Configuration()

    create_payment_usecase = providers.Factory(
        CreatePaymentUseCase,
        unit_of_work=infrastructure.unit_of_work,
    )

    get_payment_usecase = providers.Factory(
        GetPaymentUseCase,
        unit_of_work=infrastructure.unit_of_work,
    )

    process_outbox_events_usecase = providers.Factory(
        ProcessOutboxEventsUseCase,
        uow=infrastructure.unit_of_work,
        rabbit_producer=infrastructure.rabbit_producer,
    )

    process_payment_usecase = providers.Factory(
        ProcessPaymentUseCase,
        unit_of_work=infrastructure.unit_of_work,
    )
