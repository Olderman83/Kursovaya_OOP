import unittest
from src.models.aircraft import Aircraft


class TestAircraft(unittest.TestCase):

    def setUp(self):
        """Подготовка тестовых данных"""
        self.test_data = [
            "abc123",  # ICAO24
            "TEST123",  # Callsign
            "Russia",  # Origin country
            1766166618,  # time_position
            1766166618,  # last_contact
            37.6173,  # longitude
            55.7558,  # latitude
            10000.5,  # altitude
            False,  # on_ground
            250.5,  # velocity
            90.0,  # true_track
            5.0,  # vertical_rate
            None,  # sensors
            10100.0,  # geo_altitude
            "2061",  # squawk
            False,  # spi
            0  # position_source
        ]

        self.aircraft = Aircraft(self.test_data)

    def test_aircraft_creation(self):
        """Тест создания объекта самолета"""
        self.assertEqual(self.aircraft.icao24, "abc123")
        self.assertEqual(self.aircraft.callsign, "TEST123")
        self.assertEqual(self.aircraft.origin_country, "Russia")
        self.assertEqual(self.aircraft.longitude, 37.6173)
        self.assertEqual(self.aircraft.latitude, 55.7558)
        self.assertEqual(self.aircraft.altitude, 10000.5)
        self.assertEqual(self.aircraft.velocity, 250.5)
        self.assertFalse(self.aircraft.on_ground)
        self.assertEqual(self.aircraft.true_track, 90.0)
        self.assertEqual(self.aircraft.vertical_rate, 5.0)

    def test_aircraft_comparison(self):
        """Тест сравнения самолетов"""
        test_data2 = self.test_data.copy()
        test_data2[7] = 15000.0  # Изменяем высоту
        aircraft2 = Aircraft(test_data2)

        self.assertLess(self.aircraft, aircraft2)
        self.assertNotEqual(self.aircraft, aircraft2)

    def test_velocity_comparison(self):
        """Тест сравнения по скорости"""
        test_data2 = self.test_data.copy()
        test_data2[9] = 300.0  # Изменяем скорость
        aircraft2 = Aircraft(test_data2)

        result = self.aircraft.compare_by_velocity(aircraft2)
        self.assertEqual(result, -1)  # self.aircraft медленнее

        test_data3 = self.test_data.copy()
        test_data3[9] = 200.0  # Изменяем скорость
        aircraft3 = Aircraft(test_data3)

        result = self.aircraft.compare_by_velocity(aircraft3)
        self.assertEqual(result, 1)  # self.aircraft быстрее

    def test_cast_to_object_list(self):
        """Тест преобразования списка в объекты"""
        test_data_list = [self.test_data, self.test_data]
        aircrafts = Aircraft.cast_to_object_list(test_data_list)

        self.assertEqual(len(aircrafts), 2)
        self.assertIsInstance(aircrafts[0], Aircraft)

    def test_to_dict(self):
        """Тест преобразования в словарь"""
        aircraft_dict = self.aircraft.to_dict()

        self.assertEqual(aircraft_dict['icao24'], "abc123")
        self.assertEqual(aircraft_dict['callsign'], "TEST123")
        self.assertEqual(aircraft_dict['origin_country'], "Russia")
        self.assertEqual(aircraft_dict['altitude'], 10000.5)

    def test_validation_of_none_values(self):
        """Тест валидации None значений"""
        test_data_with_none = self.test_data.copy()
        test_data_with_none[1] = None  # Callsign
        test_data_with_none[7] = None  # Altitude

        aircraft = Aircraft(test_data_with_none)

        self.assertEqual(aircraft.callsign, "Unknown")
        self.assertIsNone(aircraft.altitude)


if __name__ == '__main__':
    unittest.main()
