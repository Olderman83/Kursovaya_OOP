import unittest
from unittest.mock import patch, Mock
from src.api.aircraft_api import AircraftAPI


class TestAircraftAPI(unittest.TestCase):

    def setUp(self):
        """Подготовка тестовых данных"""
        self.api = AircraftAPI()

    @patch('src.api.aircraft_api.get')
    def test_connect_success(self, mock_get):
        """Тест успешного подключения к API"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = self.api.connect()

        self.assertTrue(result)

    @patch('src.api.aircraft_api.get')
    def test_connect_failure(self, mock_get):
        """Тест неудачного подключения к API"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        result = self.api.connect()

        self.assertFalse(result)

    @patch('src.api.aircraft_api.get')
    def test_get_country_coordinates(self, mock_get):
        """Тест получения координат страны"""
        mock_response = Mock()
        mock_response.json.return_value = [
            {
                "boundingbox": ["41.6765597", "83.3362128", "-141.0027500", "-52.3237664"]
            }
        ]
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        coordinates = self.api._AircraftAPI__get_country_coordinates("Canada")

        self.assertIsNotNone(coordinates)
        self.assertEqual(len(coordinates), 4)

    @patch('src.api.aircraft_api.get')
    def get_aircraft_data(self, country):
        # Получение координат страны
        coords_response = self.get_coordinates(country)

        if not coords_response or len(coords_response) == 0:
            return []

        # Извлечение bounding box
        bbox = coords_response[0]["boundingbox"]
        min_lat, max_lat, min_lon, max_lon = map(float, bbox)

        # Получение данных о самолетах
        aircraft_response = self.get_aircraft_data_from_api()

        # Фильтрация самолетов, находящихся в bounding box страны
        filtered_aircraft = []
        for aircraft in aircraft_response.get("states", []):
            # Проверьте индексы! Обычно: индекс 5 - долгота, индекс 6 - широта
            lon = aircraft[5]  # или aircraft[5] - в вашем случае это -0.0168
            lat = aircraft[6]  # или aircraft[6] - в вашем случае это 51.0888

            if min_lon <= lon <= max_lon and min_lat <= lat <= max_lat:
                filtered_aircraft.append(aircraft)

        return filtered_aircraft


if __name__ == '__main__':
    unittest.main()
