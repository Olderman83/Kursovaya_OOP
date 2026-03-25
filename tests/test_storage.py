import unittest
import os
import tempfile
from src.storage.json_storage import JSONStorage
from src.models.aircraft import Aircraft


class TestJSONStorage(unittest.TestCase):

    def setUp(self):
        """Подготовка тестовых данных"""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.storage = JSONStorage(self.temp_file.name)

        self.test_data = [
            "abc123", "TEST123", "Russia", 1766166618, 1766166618,
            37.6173, 55.7558, 10000.5, False, 250.5, 90.0, 5.0,
            None, 10100.0, "2061", False, 0
        ]
        self.aircraft = Aircraft(self.test_data)

    def tearDown(self):
        """Очистка после тестов"""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_add_aircraft(self):
        """Тест добавления самолета"""
        result = self.storage.add_aircraft(self.aircraft)
        self.assertTrue(result)

        # Проверяем, что данные сохранились
        data = self.storage._JSONStorage__read_data()
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['icao24'], "abc123")

    def test_add_duplicate_aircraft(self):
        """Тест добавления дубликата самолета"""
        self.storage.add_aircraft(self.aircraft)
        result = self.storage.add_aircraft(self.aircraft)

        self.assertFalse(result)

    def test_add_aircrafts(self):
        """Тест добавления нескольких самолетов"""
        test_data2 = self.test_data.copy()
        test_data2[0] = "def456"
        aircraft2 = Aircraft(test_data2)

        added_count = self.storage.add_aircrafts([self.aircraft, aircraft2])

        self.assertEqual(added_count, 2)

        data = self.storage._JSONStorage__read_data()
        self.assertEqual(len(data), 2)

    def test_get_aircrafts(self):
        """Тест получения самолетов"""
        self.storage.add_aircraft(self.aircraft)

        aircrafts = self.storage.get_aircrafts()

        self.assertEqual(len(aircrafts), 1)
        self.assertEqual(aircrafts[0].icao24, "abc123")

    def test_get_aircrafts_with_filter(self):
        """Тест получения самолетов с фильтром"""
        self.storage.add_aircraft(self.aircraft)

        filtered = self.storage.get_aircrafts(origin_country="Russia")
        self.assertEqual(len(filtered), 1)

        filtered = self.storage.get_aircrafts(origin_country="USA")
        self.assertEqual(len(filtered), 0)

    def test_delete_aircraft(self):
        """Тест удаления самолета"""
        self.storage.add_aircraft(self.aircraft)

        result = self.storage.delete_aircraft("abc123")
        self.assertTrue(result)

        data = self.storage._JSONStorage__read_data()
        self.assertEqual(len(data), 0)

    def test_clear_duplicates(self):
        """Тест очистки дубликатов"""
        self.storage.add_aircraft(self.aircraft)

        # Добавляем дубликат напрямую
        data = self.storage._JSONStorage__read_data()
        data.append(self.aircraft.to_dict())
        self.storage._JSONStorage__write_data(data)

        duplicates = self.storage.clear_duplicates()

        self.assertEqual(duplicates, 1)

        data = self.storage._JSONStorage__read_data()
        self.assertEqual(len(data), 1)

    def test_delete_all(self):
        """Тест удаления всех данных"""
        self.storage.add_aircraft(self.aircraft)
        self.storage.delete_all()

        data = self.storage._JSONStorage__read_data()
        self.assertEqual(len(data), 0)


if __name__ == '__main__':
    unittest.main()
