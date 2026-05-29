from dependency_injector import containers, providers

from app.application.container import ApplicationContainer
from app.infrastructure.container import InfrastructureContainer


class AppContainer(containers.DeclarativeContainer):
    """Базовый контейнер"""

    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.presentation.payment_router",
        ]
    )

    infrastructure = providers.Container(
        InfrastructureContainer,
    )

    application = providers.Container(
        ApplicationContainer,
        infrastructure=infrastructure,
    )
