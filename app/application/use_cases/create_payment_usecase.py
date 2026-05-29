from app.application.dto import CreatePaymentResultDTO
from app.infrastructure.uow import UnitOfWork


class CreatePaymentUseCase:
    """Сценарий создания платежа."""

    def __init__(self, unit_of_work: UnitOfWork):
        self._unit_of_work = unit_of_work

    async def __call__(self, payload, idempotency_key):
        async with self._unit_of_work() as uow:
            existing_payment = await uow.payments.get_idempotency_key(
                idempotency_key=idempotency_key,
            )

            if existing_payment is not None:
                return CreatePaymentResultDTO(
                    payment_id=existing_payment.id,
                    status=existing_payment.status,
                    created_at=existing_payment.created_at,
                )

            created_payment = await uow.payments.create_payment(
                payload=payload,
                idempotency_key=idempotency_key,
            )

            await uow.outbox.create_payment_created_event(created_payment)

            await uow.commit()

            return CreatePaymentResultDTO(
                payment_id=created_payment.id,
                status=created_payment.status,
                created_at=created_payment.created_at,
            )
