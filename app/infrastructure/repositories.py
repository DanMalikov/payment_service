from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto import PaymentDTO
from app.infrastructure.models import Payment


class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_payment(self, payload, idempotency_key) -> PaymentDTO:
        payment = Payment(
            amount=payload.amount,
            currency=payload.currency,
            description=payload.description,
            metadata_=payload.metadata,
            idempotency_key=idempotency_key,
            webhook_url=str(payload.webhook_url),
        )

        self._session.add(payment)
        await self._session.flush()

        return self._convert_to_dto(payment)

    async def get_payment(self, payment_id: UUID) -> PaymentDTO | None:
        result = await self._session.execute(
            select(Payment).where(Payment.id == payment_id)
        )
        payment = result.scalar_one_or_none()
        if payment is None:
            return None
        return self._convert_to_dto(payment)

    async def get_idempotency_key(self, idempotency_key: str) -> PaymentDTO | None:
        result = await self._session.execute(
            select(Payment).where(Payment.idempotency_key == idempotency_key)
        )
        payment = result.scalar_one_or_none()
        if payment is None:
            return None

        return self._convert_to_dto(payment)

    @staticmethod
    def _convert_to_dto(payment: Payment) -> PaymentDTO:
        return PaymentDTO(
            id=payment.id,
            amount=payment.amount,
            currency=payment.currency,
            description=payment.description,
            metadata=payment.metadata_,
            status=payment.status,
            webhook_url=payment.webhook_url,
            created_at=payment.created_at,
            processed_at=payment.processed_at,
        )


# class OutboxRepository: ...
