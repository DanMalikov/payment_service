from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.dto import PaymentDTO
from app.infrastructure.models import OutboxEvent, OutboxStatus, Payment, PaymentStatus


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

    async def update_status(
        self,
        payment_id: UUID,
        status: PaymentStatus,
    ) -> PaymentDTO:
        result = await self._session.execute(
            select(Payment).where(Payment.id == payment_id)
        )
        payment = result.scalar_one_or_none()

        if payment is None:
            raise ValueError(f"Платеж {payment_id} не найден")

        payment.status = status
        payment.processed_at = datetime.now(UTC)

        await self._session.flush()
        await self._session.refresh(payment)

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


class OutboxRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_payment_created_event(self, payment: PaymentDTO) -> OutboxEvent:
        event = OutboxEvent(
            event_type="payment.created",
            payment_id=payment.id,
            payload={
                "payment_id": str(payment.id),
            },
        )

        self._session.add(event)
        await self._session.flush()
        await self._session.refresh(event)

        return event

    async def get_new_events(self, limit: int = 100) -> list[OutboxEvent]:
        result = await self._session.execute(
            select(OutboxEvent)
            .where(OutboxEvent.status == OutboxStatus.NEW)
            .order_by(OutboxEvent.created_at)
            .limit(limit)
            .with_for_update(skip_locked=True)
        )

        return list(result.scalars().all())

    async def mark_as_published(self, event_id: UUID) -> None:
        event = await self._get_event(event_id)
        if event is None:
            raise ValueError(f"Outbox event {event_id} not found")

        event.status = OutboxStatus.PUBLISHED
        event.published_at = datetime.now(UTC)

    async def mark_as_failed(self, event_id: UUID) -> None:
        event = await self._get_event(event_id)
        if event is None:
            raise ValueError(f"Outbox event {event_id} not found")

        event.status = OutboxStatus.FAILED
        event.attempts += 1

    async def increment_attempts(self, event_id: UUID) -> None:
        event = await self._get_event(event_id)
        if event is None:
            raise ValueError(f"Outbox event {event_id} not found")

        event.attempts += 1

    async def _get_event(self, event_id: UUID) -> OutboxEvent | None:
        result = await self._session.execute(
            select(OutboxEvent).where(OutboxEvent.id == event_id)
        )
        return result.scalar_one_or_none()
