from typing import List, Optional
from src.models.aircraft import Aircraft


def get_top_aircraft_by_altitude(aircrafts: List[Aircraft], n: int) -> List[Aircraft]:
    """
    Получение топ N самолетов по высоте полета

    Args:
        aircrafts: Список самолетов
        n: Количество самолетов для возврата

    Returns:
        List[Aircraft]: Отсортированный список топ N самолетов
    """
    # Фильтруем самолеты с известной высотой
    filtered = [a for a in aircrafts if a.altitude is not None]

    # Сортируем по убыванию высоты
    sorted_aircrafts = sorted(filtered, key=lambda x: x.altitude, reverse=True)

    return sorted_aircrafts[:n]


def get_aircrafts_by_country(aircrafts: List[Aircraft], country: str) -> List[Aircraft]:
    """
    Получение самолетов по стране регистрации

    Args:
        aircrafts: Список самолетов
        country: Название страны

    Returns:
        List[Aircraft]: Отфильтрованный список
    """
    return [a for a in aircrafts if a.origin_country.lower() == country.lower()]


def get_aircrafts_by_altitude_range(aircrafts: List[Aircraft],
                                    min_alt: Optional[float] = None,
                                    max_alt: Optional[float] = None) -> List[Aircraft]:
    """
    Получение самолетов в заданном диапазоне высот

    Args:
        aircrafts: Список самолетов
        min_alt: Минимальная высота
        max_alt: Максимальная высота

    Returns:
        List[Aircraft]: Отфильтрованный список
    """
    result = aircrafts

    if min_alt is not None:
        result = [a for a in result if a.altitude is not None and a.altitude >= min_alt]

    if max_alt is not None:
        result = [a for a in result if a.altitude is not None and a.altitude <= max_alt]

    return result


def get_aircrafts_on_ground(aircrafts: List[Aircraft]) -> List[Aircraft]:
    """
    Получение самолетов на земле

    Args:
        aircrafts: Список самолетов

    Returns:
        List[Aircraft]: Отфильтрованный список
    """
    return [a for a in aircrafts if a.on_ground]


def get_aircrafts_in_air(aircrafts: List[Aircraft]) -> List[Aircraft]:
    """
    Получение самолетов в воздухе

    Args:
        aircrafts: Список самолетов

    Returns:
        List[Aircraft]: Отфильтрованный список
    """
    return [a for a in aircrafts if not a.on_ground]


def print_aircrafts(aircrafts: List[Aircraft], title: str = "Самолеты") -> None:
    """
    Вывод списка самолетов в консоль

    Args:
        aircrafts: Список самолетов
        title: Заголовок вывода
    """
    if not aircrafts:
        print("Самолеты не найдены")
        return

    print(f"\n{title}:")
    print("-" * 80)
    for i, aircraft in enumerate(aircrafts, 1):
        print(f"{i}. {aircraft}")
    print("-" * 80)
    print(f"Всего: {len(aircrafts)} самолетов\n")


def validate_positive_integer(value: str) -> int:
    """
    Валидация положительного целого числа

    Args:
        value: Строка для валидации

    Returns:
        int: Валидное число

    Raises:
        ValueError: Если значение не является положительным целым числом
    """
    try:
        num = int(value)
        if num <= 0:
            raise ValueError
        return num
    except ValueError:
        raise ValueError("Введите положительное целое число")


def validate_altitude_range(value: str) -> tuple:
    """
    Валидация диапазона высот

    Args:
        value: Строка в формате "min - max" или "min" или "max"

    Returns:
        tuple: (min_alt, max_alt)
    """
    value = value.strip()
    if not value:
        return (None, None)

    if '-' in value:
        parts = value.split('-')
        min_alt = float(parts[0].strip()) if parts[0].strip() else None
        max_alt = float(parts[1].strip()) if parts[1].strip() else None
        return (min_alt, max_alt)
    else:
        alt = float(value)
        return (alt, alt)
