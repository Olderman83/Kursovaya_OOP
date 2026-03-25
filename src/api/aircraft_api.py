from typing import List, Dict, Any, Optional
from requests import get, Response, RequestException
from src.api.abstract_api import AbstractAPI


class AircraftAPI(AbstractAPI):
    """Класс для работы с API OpenSky и Nominatim"""

    def __init__(self) -> None:
        """Инициализация класса с базовыми URL"""
        self.__openstreetmap_url: str = 'https://nominatim.openstreetmap.org/search'
        self.__opensky_url: str = 'https://opensky-network.org/api/states/all'
        self.__connected: bool = False

    def connect(self) -> bool:
        """
        Проверка подключения к API

        Returns:
            bool: True если подключение успешно, иначе False
        """
        try:
            # Проверяем доступность OpenSky API
            response: Response = get(
                url=self.__opensky_url,
                params={'lamin': 0, 'lamax': 0, 'lomin': 0, 'lomax': 0},
                timeout=5
            )
            self.__connected = response.status_code == 200
            return self.__connected
        except RequestException:
            self.__connected = False
            return False

    def __get_country_coordinates(self, country: str) -> Optional[List[str]]:
        """
        Получение географических координат страны через Nominatim API

        Args:
            country: Название страны

        Returns:
            Optional[List[str]]: Список координат [south, north, west, east] или None
        """
        headers: Dict[str, str] = {
            'User-Agent': 'aircraft-tracker/1.0'
        }

        params: Dict[str, Any] = {
            'country': country,
            'format': 'json',
            'limit': 1,
        }

        try:
            response: Response = get(
                url=self.__openstreetmap_url,
                params=params,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()

            data: List[Dict[str, Any]] = response.json()

            if not data:
                return None

            boundingbox: List[str] = data[0].get('boundingbox', [])
            return boundingbox if boundingbox else None

        except (RequestException, KeyError, IndexError, ValueError):
            return None

    def get_aircraft_data(self, country: str) -> List[Dict[str, Any]]:
        """
        Получение данных о самолетах в воздушном пространстве страны

        Args:
            country: Название страны

        Returns:
            List[Dict[str, Any]]: Список словарей с данными о самолетах
        """
        if not self.__connected:
            self.connect()

        # Получаем координаты страны
        coordinates: Optional[List[str]] = self.__get_country_coordinates(country)

        if not coordinates:
            return []

        # Параметры для фильтрации самолетов
        params: Dict[str, str] = {
            'lamin': coordinates[0],
            'lamax': coordinates[1],
            'lomin': coordinates[2],
            'lomax': coordinates[3],
        }

        try:
            response: Response = get(
                url=self.__opensky_url,
                params=params,
                timeout=10
            )
            response.raise_for_status()

            data: Dict[str, Any] = response.json()
            return data.get('states', [])

        except RequestException:
            return []
