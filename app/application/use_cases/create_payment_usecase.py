from app.infrastructure.uow import UnitOfWork


class CreatePaymentUseCase:
    def __init__(
        self,
        uow: UnitOfWork,
    ):
        self._uow = uow

    def __call__(self): ...
