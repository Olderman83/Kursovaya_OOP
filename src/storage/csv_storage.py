import csv
import os
from typing import List, Dict, Any
from src.storage.abstract_storage import AbstractStorage
from src.models.aircraft import Aircraft


class CSVStorage(AbstractStorage):
    """Класс для работы с CSV-файлами (дополнительный формат)"""

    def __init__(self, filename: str = 'data/aircraft_data.csv') -> None:
        """
        Инициализация хранилища CSV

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
            with open(self.__filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['icao24', 'callsign', 'origin_country', 'longitude',
                                 'latitude', 'altitude', 'velocity', 'on_ground',
                                 'true_track', 'vertical_rate'])

    def __read_data(self) -> List[Dict[str, Any]]:
        """Чтение данных из CSV файла"""
        data = []
        try:
            with open(self.__filename, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = list(reader)

                # Преобразуем типы данных
                for row in data:
                    row['longitude'] = float(row['longitude']) if row['longitude'] else None
                    row['latitude'] = float(row['latitude']) if row['latitude'] else None
                    row['altitude'] = float(row['altitude']) if row['altitude'] else None
                    row['velocity'] = float(row['velocity']) if row['velocity'] else None
                    row['on_ground'] = row['on_ground'].lower() == 'true' if row['on_ground'] else False
                    row['true_track'] = float(row['true_track']) if row['true_track'] else None
                    row['vertical_rate'] = float(row['vertical_rate']) if row['vertical_rate'] else None
        except (IOError, OSError, ValueError):
            pass
        return data

    def __write_data(self, data: List[Dict[str, Any]]) -> bool:
        """Запись данных в CSV файл"""
        try:
            with open(self.__filename, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['icao24', 'callsign', 'origin_country', 'longitude',
                              'latitude', 'altitude', 'velocity', 'on_ground',
                              'true_track', 'vertical_rate']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            return True
        except (IOError, OSError):
            return False

    def add_aircraft(self, aircraft: Aircraft) -> bool:
        """Добавление самолета в CSV файл"""
        data = self.__read_data()
        aircraft_dict = aircraft.to_dict()

        # Проверка на дубликаты
        if any(item['icao24'] == aircraft_dict['icao24'] for item in data):
            return False

        # Преобразуем None в пустые строки для CSV
        for key, value in aircraft_dict.items():
            if value is None:
                aircraft_dict[key] = ''

        data.append(aircraft_dict)
        return self.__write_data(data)

    def add_aircrafts(self, aircrafts: List[Aircraft]) -> int:
        """Добавление нескольких самолетов"""
        if not aircrafts:
            return 0

        data = self.__read_data()
        existing_icaos = {item['icao24'] for item in data}

        added_count = 0
        for aircraft in aircrafts:
            aircraft_dict = aircraft.to_dict()
            if aircraft_dict['icao24'] not in existing_icaos:
                # Преобразуем None в пустые строки для CSV
                for key, value in aircraft_dict.items():
                    if value is None:
                        aircraft_dict[key] = ''
                data.append(aircraft_dict)
                existing_icaos.add(aircraft_dict['icao24'])
                added_count += 1

        self.__write_data(data)
        return added_count

    def get_aircrafts(self, **kwargs) -> List[Aircraft]:
        """Получение самолетов с фильтрацией"""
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
            aircraft_list = [
                item['icao24'],
                item['callsign'],
                item['origin_country'],
                0, 0,  # time_position, last_contact
                item['longitude'],
                item['latitude'],
                item['altitude'],
                item['on_ground'],
                item['velocity'],
                item['true_track'],
                item['vertical_rate'],
                None, None, None, False, 0
            ]
            try:
                aircraft = Aircraft(aircraft_list)
                aircrafts.append(aircraft)
            except (IndexError, ValueError):
                continue

        return aircrafts

    def delete_aircraft(self, icao24: str) -> bool:
        """Удаление самолета по ICAO24"""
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
        """Очистка дубликатов"""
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
