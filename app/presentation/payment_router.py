from typing import Annotated
from uuid import UUID

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.application.dto import CreatePaymentDTO, CreatePaymentResultDTO, PaymentDTO
from app.application.exceptions import PaymentNotFoundError
from app.application.use_cases.create_payment_usecase import CreatePaymentUseCase
from app.application.use_cases.get_payment_usecase import GetPaymentUseCase
from app.container import AppContainer
from app.presentation.auth import verify_api_key

payment_router = APIRouter(
    prefix="/api/v1/payments", tags=["payments"], dependencies=[Depends(verify_api_key)]
)


class PaymentCreateRequest(CreatePaymentDTO):
    pass


class PaymentCreateResponse(CreatePaymentResultDTO):
    pass


class PaymentResponse(PaymentDTO):
    pass


@payment_router.get("/{payment_id}", response_model=PaymentResponse)
@inject
async def get_payment(
    payment_id: UUID,
    get_payment_usecase: GetPaymentUseCase = Depends(
        Provide[AppContainer.application.get_payment_usecase]
    ),
):
    """Получение информации о платеже"""

    try:
        result = await get_payment_usecase(payment_id)
    except PaymentNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return result


@payment_router.post(
    "/", response_model=PaymentCreateResponse, status_code=status.HTTP_202_ACCEPTED
)
@inject
async def create_payment(
    payload: PaymentCreateRequest,
    idempotency_key: Annotated[
        str,
        Header(alias="Idempotency-Key", min_length=1),
    ],
    create_payment_usecase: CreatePaymentUseCase = Depends(
        Provide[AppContainer.application.create_payment_usecase]
    ),
):
    """Создание платежа"""

    return await create_payment_usecase(
        payload=payload,
        idempotency_key=idempotency_key,
    )
