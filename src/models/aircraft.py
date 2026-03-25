from typing import Optional, List, Dict, Any
from functools import total_ordering


@total_ordering
class Aircraft:
    """Класс для работы с информацией о самолетах"""

    __slots__ = ('__icao24', '__callsign', '__origin_country', '__longitude',
                 '__latitude', '__altitude', '__velocity', '__on_ground',
                 '__true_track', '__vertical_rate')

    def __init__(self, aircraft_data: List[Any]) -> None:
        """
        Инициализация объекта самолета

        Args:
            aircraft_data: Список данных о самолете из OpenSky API
        """
        self.__icao24: str = self.__validate_string(aircraft_data[0], 'ICAO24')
        self.__callsign: str = self.__validate_string(aircraft_data[1], 'callsign')
        self.__origin_country: str = self.__validate_string(aircraft_data[2], 'origin country')
        self.__longitude: Optional[float] = self.__validate_float(aircraft_data[5], 'longitude')
        self.__latitude: Optional[float] = self.__validate_float(aircraft_data[6], 'latitude')
        self.__altitude: Optional[float] = self.__validate_float(aircraft_data[7], 'altitude')
        self.__velocity: Optional[float] = self.__validate_float(aircraft_data[9], 'velocity')
        self.__on_ground: bool = self.__validate_bool(aircraft_data[8], 'on_ground')
        self.__true_track: Optional[float] = self.__validate_float(aircraft_data[10], 'true track')
        self.__vertical_rate: Optional[float] = self.__validate_float(aircraft_data[11], 'vertical rate')

    @staticmethod
    def __validate_string(value: Any, field_name: str) -> str:
        """
        Валидация строковых значений

        Args:
            value: Проверяемое значение
            field_name: Название поля

        Returns:
            str: Валидная строка
        """
        if value is None:
            return 'Unknown'
        return str(value).strip() if str(value).strip() else 'Unknown'

    @staticmethod
    def __validate_float(value: Any, field_name: str) -> Optional[float]:
        """
        Валидация числовых значений

        Args:
            value: Проверяемое значение
            field_name: Название поля

        Returns:
            Optional[float]: Валидное число или None
        """
        if value is None:
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def __validate_bool(value: Any, field_name: str) -> bool:
        """
        Валидация булевых значений

        Args:
            value: Проверяемое значение
            field_name: Название поля

        Returns:
            bool: Валидное булево значение
        """
        if value is None:
            return False
        return bool(value)

    @property
    def icao24(self) -> str:
        """Уникальный идентификатор борта"""
        return self.__icao24

    @property
    def callsign(self) -> str:
        """Позывной рейса"""
        return self.__callsign

    @property
    def origin_country(self) -> str:
        """Страна регистрации ВС"""
        return self.__origin_country

    @property
    def altitude(self) -> Optional[float]:
        """Высота полета в метрах"""
        return self.__altitude

    @property
    def velocity(self) -> Optional[float]:
        """Скорость полета в м/с"""
        return self.__velocity

    @property
    def longitude(self) -> Optional[float]:
        """Долгота"""
        return self.__longitude

    @property
    def latitude(self) -> Optional[float]:
        """Широта"""
        return self.__latitude

    @property
    def on_ground(self) -> bool:
        """Находится ли самолет на земле"""
        return self.__on_ground

    @property
    def true_track(self) -> Optional[float]:
        """Курс в градусах"""
        return self.__true_track

    @property
    def vertical_rate(self) -> Optional[float]:
        """Вертикальная скорость в м/с"""
        return self.__vertical_rate

    def __eq__(self, other: Any) -> bool:
        """Сравнение самолетов по высоте"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        return self.altitude == other.altitude

    def __lt__(self, other: Any) -> bool:
        """Сравнение для сортировки по высоте (меньше значит ниже)"""
        if not isinstance(other, Aircraft):
            return NotImplemented

        if self.altitude is None and other.altitude is None:
            return False
        if self.altitude is None:
            return True
        if other.altitude is None:
            return False
        return self.altitude < other.altitude

    def compare_by_velocity(self, other: 'Aircraft') -> int:
        """
        Сравнение самолетов по скорости

        Args:
            other: Другой самолет для сравнения

        Returns:
            int: -1 если скорость меньше, 0 если равны, 1 если больше
        """
        if self.velocity is None and other.velocity is None:
            return 0
        if self.velocity is None:
            return -1
        if other.velocity is None:
            return 1

        if self.velocity < other.velocity:
            return -1
        elif self.velocity > other.velocity:
            return 1
        return 0

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование объекта в словарь для сохранения

        Returns:
            Dict[str, Any]: Словарь с данными самолета
        """
        return {
            'icao24': self.__icao24,
            'callsign': self.__callsign,
            'origin_country': self.__origin_country,
            'longitude': self.__longitude,
            'latitude': self.__latitude,
            'altitude': self.__altitude,
            'velocity': self.__velocity,
            'on_ground': self.__on_ground,
            'true_track': self.__true_track,
            'vertical_rate': self.__vertical_rate
        }

    @classmethod
    def cast_to_object_list(cls, aircrafts_data: List[List[Any]]) -> List['Aircraft']:
        """
        Преобразование списка данных в список объектов Aircraft

        Args:
            aircrafts_data: Список списков с данными о самолетах

        Returns:
            List[Aircraft]: Список объектов Aircraft
        """
        aircrafts: List['Aircraft'] = []
        for data in aircrafts_data:
            try:
                aircraft = cls(data)
                aircrafts.append(aircraft)
            except (IndexError, ValueError):
                continue
        return aircrafts

    def __str__(self) -> str:
        """Строковое представление самолета"""
        altitude_str = f"{self.altitude:.0f} м" if self.altitude is not None else "неизвестно"
        velocity_str = f"{self.velocity:.1f} м/с" if self.velocity is not None else "неизвестно"

        return (f"Самолет {self.callsign} ({self.icao24}) | "
                f"Страна: {self.origin_country} | "
                f"Высота: {altitude_str} | "
                f"Скорость: {velocity_str}")
