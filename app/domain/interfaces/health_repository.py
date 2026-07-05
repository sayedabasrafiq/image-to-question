from abc import ABC, abstractmethod

from app.domain.entities.health import ComponentHealth


class HealthRepository(ABC):
    @abstractmethod
    def check_database(self) -> ComponentHealth:
        raise NotImplementedError
