import json
import os
from typing import List, Dict, Any
from src.storage.abstract_storage import AbstractStorage
from src.models.aircraft import Aircraft


class JSONStorage(AbstractStorage):
    """Класс для работы с JSON-файлами"""

    def __init__(self, filename: str = 'data/aircraft_data.json') -> None:
        """
        Инициализация хранилища JSON

        Args:
            filename: Имя файла для сохранения данных
        """
        self.__filename: str = filename
        self.__ensure_file_exists()

    def __ensure_file_exists(self) -> None:
        """Создание файла и директории если они не существуют"""
        directory = os.path.dirname(self.__filename)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        if not os.path.exists(self.__filename):
            with open(self.__filename, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    def __read_data(self) -> List[Dict[str, Any]]:
        """
        Чтение данных из файла

        Returns:
            List[Dict[str, Any]]: Список словарей с данными
        """
        try:
            with open(self.__filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def __write_data(self, data: List[Dict[str, Any]]) -> bool:
        """
        Запись данных в файл

        Args:
            data: Данные для записи

        Returns:
            bool: True если запись успешна
        """
        try:
            with open(self.__filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except (IOError, OSError):
            return False

    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """
        Добавление одного самолета в файл

        Args:
            aircraft: Объект самолета

        Returns:
            bool: True если добавление успешно
        """
        data = self.__read_data()
        aircraft_dict = aircraft.to_dict()

        # Проверка на дубликаты
        if any(item['icao24'] == aircraft_dict['icao24'] for item in data):
            return False

        data.append(aircraft_dict)
        return self.__write_data(data)

    def add_aircrafts(self, aircrafts: List[Aircraft]) -> int:
        """
        Добавление нескольких самолетов

        Args:
            aircrafts: Список объектов самолетов

        Returns:
            int: Количество успешно добавленных самолетов
        """
        if not aircrafts:
            return 0

        data = self.__read_data()
        existing_icaos = {item['icao24'] for item in data}

        added_count = 0
        for aircraft in aircrafts:
            aircraft_dict = aircraft.to_dict()
            if aircraft_dict['icao24'] not in existing_icaos:
                data.append(aircraft_dict)
                existing_icaos.add(aircraft_dict['icao24'])
                added_count += 1

        self.__write_data(data)
        return added_count

    def get_aircrafts(self, **kwargs) -> List[Aircraft]:
        """
        Получение самолетов с фильтрацией

        Args:
            **kwargs: Параметры фильтрации (origin_country, min_altitude, max_altitude, on_ground)

        Returns:
            List[Aircraft]: Список объектов Aircraft
        """
        data = self.__read_data()

        # Применяем фильтры
        if 'origin_country' in kwargs and kwargs['origin_country']:
            data = [item for item in data
                    if item['origin_country'].lower() == kwargs['origin_country'].lower()]

        if 'min_altitude' in kwargs and kwargs['min_altitude'] is not None:
            data = [item for item in data
                    if item['altitude'] is not None and item['altitude'] >= kwargs['min_altitude']]

        if 'max_altitude' in kwargs and kwargs['max_altitude'] is not None:
            data = [item for item in data
                    if item['altitude'] is not None and item['altitude'] <= kwargs['max_altitude']]

        if 'on_ground' in kwargs and kwargs['on_ground'] is not None:
            data = [item for item in data
                    if item['on_ground'] == kwargs['on_ground']]

        # Преобразуем обратно в объекты Aircraft
        aircrafts = []
        for item in data:
            # Создаем список в формате OpenSky для конструктора
            aircraft_list = [
                item['icao24'],
                item['callsign'],
                item['origin_country'],
                0,  # time_position
                0,  # last_contact
                item['longitude'],
                item['latitude'],
                item['altitude'],
                item['on_ground'],
                item['velocity'],
                item['true_track'],
                item['vertical_rate'],
                None,  # sensors
                None,  # geo_altitude
                None,  # squawk
                False,  # spi
                0  # position_source
            ]
            try:
                aircraft = Aircraft(aircraft_list)
                aircrafts.append(aircraft)
            except (IndexError, ValueError):
                continue

        return aircrafts

    def delete_aircraft(self, icao24: str) -> bool:
        """
        Удаление самолета по ICAO24

        Args:
            icao24: Уникальный идентификатор

        Returns:
            bool: True если удаление успешно
        """
        data = self.__read_data()
        initial_length = len(data)
        data = [item for item in data if item['icao24'] != icao24]

        if len(data) == initial_length:
            return False

        return self.__write_data(data)

    def delete_all(self) -> bool:
        """Удаление всех данных"""
        return self.__write_data([])

    def clear_duplicates(self) -> int:
        """
        Очистка дубликатов

        Returns:
            int: Количество удаленных дубликатов
        """
        data = self.__read_data()
        seen = set()
        unique_data = []
        duplicates_count = 0

        for item in data:
            icao = item['icao24']
            if icao not in seen:
                seen.add(icao)
                unique_data.append(item)
            else:
                duplicates_count += 1

        if duplicates_count > 0:
            self.__write_data(unique_data)

        return duplicates_count
