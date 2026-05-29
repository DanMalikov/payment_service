from sqlalchemy.ext.asyncio import AsyncSession


class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def create_payment(self): ...

    def get_payment(self): ...


class OutboxRepository: ...
