from abc import ABC, abstractmethod
from typing import List
from src.models.aircraft import Aircraft


class AbstractStorage(ABC):
    """Абстрактный класс для работы с хранилищем данных"""

    @abstractmethod
    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Добавление информации о самолете"""
        pass

    @abstractmethod
    def add_aircrafts(self, aircrafts: List[Aircraft]) -> int:
        """Добавление нескольких самолетов"""
        pass

    @abstractmethod
    def get_aircrafts(self, **kwargs) -> List[Aircraft]:
        """Получение данных о самолетах по критериям"""
        pass

    @abstractmethod
    def delete_aircraft(self, icao24: str) -> bool:
        """Удаление информации о самолете"""
        pass

    @abstractmethod
    def delete_all(self) -> bool:
        """Удаление всех данных"""
        pass

    @abstractmethod
    def clear_duplicates(self) -> int:
        """Очистка дубликатов"""
        pass
