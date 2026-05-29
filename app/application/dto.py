from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

from app.infrastructure.models import PaymentCurrency, PaymentStatus


class CreatePaymentDTO(BaseModel):
    amount: Decimal = Field(ge=0)
    currency: PaymentCurrency
    description: str | None = None
    metadata: dict = Field(default_factory=dict)
    webhook_url: AnyHttpUrl

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "amount": 1500.50,
                "currency": "RUB",
                "description": "Оплата заказа №123",
                "metadata": {
                    "order_id": "123",
                    "customer_id": "456",
                },
                "webhook_url": "https://example.com/webhooks/payment",
            }
        }
    )


class CreatePaymentResultDTO(BaseModel):
    payment_id: UUID
    status: PaymentStatus
    created_at: datetime

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "payment_id": "8f5f3ffc-aa76-4297-8851-aebee046346f",
                "status": "pending",
                "created_at": "2022-02-22T12:22:22.355203Z",
            }
        }
    )


class PaymentDTO(BaseModel):
    id: UUID
    amount: Decimal
    currency: PaymentCurrency
    description: str | None
    metadata: dict
    status: PaymentStatus
    webhook_url: str
    created_at: datetime
    processed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
