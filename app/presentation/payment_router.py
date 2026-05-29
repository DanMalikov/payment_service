from fastapi import APIRouter

payment_router = APIRouter(prefix="/api/v1/payments", tags=["payments"])


@payment_router.get("/{payment_id}")
async def get_payment_info():
    """Получение информации о платеже"""
    return ""


@payment_router.post("/")
async def create_payment():
    """"""
    return ""
