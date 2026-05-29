from fastapi import FastAPI

from app.presentation.payment_router import payment_router
from app.utils.create_container import create_container
from app.utils.logger import configure_logging

configure_logging()
container = create_container()

app = FastAPI()
app.container = container
app.include_router(payment_router)


@app.get("/")
async def main():
    return {"message": "main page"}
