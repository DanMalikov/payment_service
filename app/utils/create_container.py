from app.container import AppContainer


def create_container() -> AppContainer:
    """Настройка контейнера с зависимостями сервиса"""
    container = AppContainer()
    container.wire(
        modules=[
            "app.presentation.payment_router",
        ]
    )
    return container
