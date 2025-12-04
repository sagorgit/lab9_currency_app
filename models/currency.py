"""Модуль с моделью доменного объекта 'Валюта'."""

from __future__ import annotations


class Currency:
    """Модель валюты в бизнес-логике приложения.

    Экземпляр класса описывает одну валюту: её числовой код,
    буквенный код, человекочитаемое название, текущий курс и номинал.
    """

    def __init__(
        self,
        num_code: str,
        char_code: str,
        name: str,
        value: float,
        nominal: int,
    ) -> None:
        """Создать объект валюты с базовыми проверками данных.

        Args:
            num_code: Числовой код валюты (например, "840").
            char_code: Буквенный код валюты (например, "USD").
            name: Полное название валюты.
            value: Курс валюты по отношению к рублю.
            nominal: Номинал, для которого указан курс (обычно 1).
        """
        self.__num_code: str = num_code
        self.char_code = char_code  # идёт через setter с валидацией
        self.__name: str = name
        self.value = value  # идёт через setter с валидацией
        self.__nominal: int = nominal

    @property
    def num_code(self) -> str:
        """Вернуть числовой код валюты."""
        return self.__num_code

    @property
    def char_code(self) -> str:
        """Вернуть буквенный код валюты (например, 'USD')."""
        return self.__char_code

    @char_code.setter
    def char_code(self, val: str) -> None:
        """Установить буквенный код валюты с простой валидацией.

        Код должен состоять ровно из трёх символов.
        Сохраняется в верхнем регистре.
        """
        if len(val) != 3:
            raise ValueError("Код валюты должен состоять из 3 символов")
        self.__char_code = val.upper()

    @property
    def name(self) -> str:
        """Вернуть полное название валюты."""
        return self.__name

    @property
    def value(self) -> float:
        """Вернуть текущий курс валюты."""
        return self.__value

    @value.setter
    def value(self, val: float) -> None:
        """Установить курс валюты с проверкой на неотрицательность.

        Курс не может быть отрицательным, при попытке установить
        отрицательное значение будет выброшено исключение ValueError.
        """
        if val < 0:
            raise ValueError("Курс валюты не может быть отрицательным")
        self.__value = val

    @property
    def nominal(self) -> int:
        """Вернуть номинал, к которому относится курс."""
        return self.__nominal

    def __repr__(self) -> str:
        """Вернуть строковое представление объекта для отладки."""
        return (
            f"Currency(num_code={self.__num_code!r}, "
            f"char_code={self.__char_code!r}, "
            f"name={self.__name!r}, "
            f"value={self.__value!r}, "
            f"nominal={self.__nominal!r})"
        )