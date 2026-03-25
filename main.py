import sys
from src.api.aircraft_api import AircraftAPI
from src.models.aircraft import Aircraft
from src.storage.json_storage import JSONStorage
from src.utils.helpers import (
    get_top_aircraft_by_altitude,
    get_aircrafts_by_country,
    get_aircrafts_by_altitude_range,
    print_aircrafts,
    validate_positive_integer,
    validate_altitude_range
)


def clear_screen() -> None:
    """Очистка экрана консоли"""
    print("\n" * 100)


def show_menu() -> None:
    """Отображение главного меню"""
    print("\n" + "=" * 50)
    print("АВИАЦИОННЫЙ ТРЕКЕР".center(50))
    print("=" * 50)
    print("1. Получить данные о самолетах по стране")
    print("2. Показать топ N самолетов по высоте")
    print("3. Поиск самолетов по стране регистрации")
    print("4. Поиск самолетов по диапазону высот")
    print("5. Показать все сохраненные самолеты")
    print("6. Очистить все данные")
    print("0. Выход")
    print("=" * 50)


def get_country_data(api: AircraftAPI, storage: JSONStorage) -> None:
    """
    Получение данных о самолетах по названию страны

    Args:
        api: Экземпляр API
        storage: Экземпляр хранилища
    """
    country = input("\nВведите название страны (например, Canada, Russia, France): ").strip()

    if not country:
        print("Название страны не может быть пустым")
        return

    print(f"\nПолучение данных о самолетах в воздушном пространстве {country}...")

    # Получаем данные из API
    aircrafts_data = api.get_aircraft_data(country)

    if not aircrafts_data:
        print(f"Не удалось получить данные для страны {country}")
        return

    # Преобразуем в объекты Aircraft
    aircrafts = Aircraft.cast_to_object_list(aircrafts_data)

    if not aircrafts:
        print("Самолеты не найдены")
        return

    # Сохраняем в хранилище
    added_count = storage.add_aircrafts(aircrafts)

    print(f"\nНайдено самолетов: {len(aircrafts)}")
    print(f"Добавлено новых: {added_count}")

    # Показываем первые 10
    print_aircrafts(aircrafts[:10], f"Первые 10 самолетов в {country}")


def show_top_by_altitude(storage: JSONStorage) -> None:
    """
    Показ топ N самолетов по высоте

    Args:
        storage: Экземпляр хранилища
    """
    try:
        n_input = input("\nВведите количество самолетов для топа: ").strip()
        n = validate_positive_integer(n_input)

        # Получаем все самолеты
        all_aircrafts = storage.get_aircrafts()

        if not all_aircrafts:
            print("Нет сохраненных данных о самолетах")
            return

        # Получаем топ N
        top_aircrafts = get_top_aircraft_by_altitude(all_aircrafts, n)

        if not top_aircrafts:
            print("Самолеты с известной высотой не найдены")
            return

        print_aircrafts(top_aircrafts, f"Топ {n} самолетов по высоте")

    except ValueError as e:
        print(f"Ошибка: {e}")


def search_by_country(storage: JSONStorage) -> None:
    """
    Поиск самолетов по стране регистрации

    Args:
        storage: Экземпляр хранилища
    """
    country = input("\nВведите страну регистрации: ").strip()

    if not country:
        print("Название страны не может быть пустым")
        return

    # Получаем самолеты по стране
    all_aircrafts = storage.get_aircrafts()
    filtered = get_aircrafts_by_country(all_aircrafts, country)

    if not filtered:
        print(f"Самолеты из страны {country} не найдены")
        return

    print_aircrafts(filtered, f"Самолеты из страны {country}")


def search_by_altitude_range(storage: JSONStorage) -> None:
    """
    Поиск самолетов по диапазону высот

    Args:
        storage: Экземпляр хранилища
    """
    print("\nВведите диапазон высот (в метрах):")
    print("Примеры:")
    print("  10000 - 20000  - от 10000 до 20000")
    print("  15000          - точная высота 15000")
    print("  - 20000        - до 20000")
    print("  10000 -        - от 10000 и выше")

    range_input = input("Диапазон: ").strip()

    try:
        min_alt, max_alt = validate_altitude_range(range_input)

        # Получаем самолеты в диапазоне
        all_aircrafts = storage.get_aircrafts()
        filtered = get_aircrafts_by_altitude_range(all_aircrafts, min_alt, max_alt)

        if not filtered:
            print("Самолеты в заданном диапазоне высот не найдены")
            return

        range_str = ""
        if min_alt is not None and max_alt is not None:
            range_str = f"{min_alt} - {max_alt} м"
        elif min_alt is not None:
            range_str = f"от {min_alt} м"
        elif max_alt is not None:
            range_str = f"до {max_alt} м"

        print_aircrafts(filtered, f"Самолеты на высоте {range_str}")

    except ValueError as e:
        print(f"Ошибка: {e}")


def show_all_aircrafts(storage: JSONStorage) -> None:
    """
    Показ всех сохраненных самолетов

    Args:
        storage: Экземпляр хранилища
    """
    all_aircrafts = storage.get_aircrafts()

    if not all_aircrafts:
        print("Нет сохраненных данных о самолетах")
        return

    print_aircrafts(all_aircrafts, "Все сохраненные самолеты")

    # Дополнительная статистика
    in_air = [a for a in all_aircrafts if not a.on_ground]
    on_ground = [a for a in all_aircrafts if a.on_ground]

    print("\nСтатистика:")
    print(f"  Всего самолетов: {len(all_aircrafts)}")
    print(f"  В воздухе: {len(in_air)}")
    print(f"  На земле: {len(on_ground)}")


def clear_all_data(storage: JSONStorage) -> None:
    """
    Очистка всех данных

    Args:
        storage: Экземпляр хранилища
    """
    confirm = input("\nВы уверены, что хотите удалить все данные? (y/n): ").strip().lower()

    if confirm == 'y':
        if storage.delete_all():
            print("Все данные успешно удалены")
        else:
            print("Ошибка при удалении данных")
    else:
        print("Операция отменена")


def main() -> None:
    """Главная функция программы"""
    try:
        # Инициализация компонентов
        api = AircraftAPI()
        storage = JSONStorage()

        # Проверяем подключение к API
        if not api.connect():
            print("Предупреждение: Не удалось подключиться к API")
            print("Проверьте интернет-соединение")

        while True:
            show_menu()
            choice = input("\nВыберите действие (0-6): ").strip()

            if choice == '0':
                print("\nДо свидания!")
                sys.exit(0)

            elif choice == '1':
                get_country_data(api, storage)

            elif choice == '2':
                show_top_by_altitude(storage)

            elif choice == '3':
                search_by_country(storage)

            elif choice == '4':
                search_by_altitude_range(storage)

            elif choice == '5':
                show_all_aircrafts(storage)

            elif choice == '6':
                clear_all_data(storage)

            else:
                print("Неверный выбор. Пожалуйста, выберите 0-6")

            input("\nНажмите Enter для продолжения...")
            clear_screen()

    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\nПроизошла ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
