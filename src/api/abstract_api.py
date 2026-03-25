from abc import ABC, abstractmethod
from typing import List, Dict, Any


class AbstractAPI(ABC):
    """Абстрактный класс для работы с API"""

    @abstractmethod
    def connect(self) -> bool:
        """Подключение к API"""
        pass

    @abstractmethod
    def get_aircraft_data(self, country: str) -> List[Dict[str, Any]]:
        """Получение данных о самолетах по названию страны"""
        pass
