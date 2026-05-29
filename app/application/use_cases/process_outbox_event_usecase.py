from app.infrastructure.uow import UnitOfWork


class ProcessOutboxEventsUseCase:
    """Реализация паттерна Outbox"""

    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def __call__(self): ...
