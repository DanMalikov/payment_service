from app.infrastructure.uow import UnitOfWork


class GetPaymentUseCase:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def __call__(self): ...
