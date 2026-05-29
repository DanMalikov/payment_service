import logging
from uuid import UUID

from app.application.exceptions import PaymentNotFoundError
from app.infrastructure.uow import UnitOfWork

logger = logging.getLogger(__name__)


class GetPaymentUseCase:
    """Use case для получения платежа"""

    def __init__(self, unit_of_work: UnitOfWork):
        self._unit_of_work = unit_of_work

    async def __call__(self, payment_id: UUID):
        async with self._unit_of_work() as uow:
            result = await uow.payments.get_payment(payment_id=payment_id)

            if result is None:
                logger.exception("Платеж payment_id=%s не найден", payment_id)

                raise PaymentNotFoundError(f"Платеж {payment_id} не найден")

            logger.info("Получен платеж payment_id=%s", result.id)

            return result
