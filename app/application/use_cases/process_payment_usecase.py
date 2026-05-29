import asyncio
import logging
import random
from uuid import UUID

import httpx

from app.config import settings
from app.infrastructure.models import PaymentStatus
from app.infrastructure.uow import UnitOfWork

logger = logging.getLogger(__name__)


class ProcessPaymentUseCase:
    def __init__(self, unit_of_work: UnitOfWork):
        self._unit_of_work = unit_of_work

    async def __call__(self, payment_id: UUID) -> None:
        async with self._unit_of_work() as uow:
            payment = await uow.payments.get_payment(payment_id=payment_id)

        if payment is None:
            raise ValueError(f"Платеж {payment_id} не найден")

        if payment.status == PaymentStatus.PENDING:
            await asyncio.sleep(random.randint(2, 5))

            status = (
                PaymentStatus.SUCCEEDED
                if random.random() <= 0.9
                else PaymentStatus.FAILED
            )

            async with self._unit_of_work() as uow:
                payment = await uow.payments.update_status(
                    payment_id=payment_id,
                    status=status,
                )
                await uow.commit()

        await self._send_webhook_with_retry(payment)

    async def _send_webhook_with_retry(self, payment) -> None:
        payload = {
            "payment_id": str(payment.id),
            "status": payment.status.value,
            "amount": str(payment.amount),
            "currency": payment.currency.value,
            "processed_at": (
                payment.processed_at.isoformat()
                if payment.processed_at is not None
                else None
            ),
        }

        last_exception: Exception | None = None

        for attempt in range(1, settings.webhook_max_attempts + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=settings.webhook_timeout_seconds,
                ) as client:
                    response = await client.post(
                        payment.webhook_url,
                        json=payload,
                    )
                    response.raise_for_status()

                return

            except Exception as exc:
                last_exception = exc
                logger.warning(
                    "Webhook отправить не удалось. payment_id=%s attempt=%s",
                    payment.id,
                    attempt,
                    exc_info=True,
                )

                if attempt < settings.webhook_max_attempts:
                    await asyncio.sleep(2 ** (attempt - 1))

        raise RuntimeError(
            f"Webhook failed after {settings.webhook_max_attempts} attempts"
        ) from last_exception
