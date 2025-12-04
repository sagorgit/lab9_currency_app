"""Модуль с контроллером для работы с валютами."""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from controllers.databasecontroller import CurrencyRatesCRUD
from models.currency import Currency


class CurrencyController:
    """Контроллер бизнес-логики для сущности Currency.

    Этот класс не работает напрямую с SQLite. Вместо этого он
    использует класс CurrencyRatesCRUD для доступа к базе данных
    и преобразует данные в объекты модели Currency, если это нужно.
    """

    def __init__(self, db_controller: CurrencyRatesCRUD) -> None:
        """Создать контроллер валют.

        Args:
            db_controller: Экземпляр CurrencyRatesCRUD, который
                отвечает за работу с базой данных.
        """
        self._db: CurrencyRatesCRUD = db_controller

    # ---------- Методы для чтения данных ----------

    def list_currencies(self) -> list[Mapping[str, Any]]:
        """Вернуть список всех валют в виде словарей.

        Данные читаются из базы с помощью CurrencyRatesCRUD,
        затем каждая строка преобразуется в обычный словарь.
        Такой формат удобен для передачи в шаблоны Jinja2.
        """
        rows = self._db.read_currencies()
        currencies: list[Mapping[str, Any]] = [dict(row) for row in rows]
        return currencies

    def list_models(self) -> list[Currency]:
        """Вернуть список всех валют в виде объектов модели Currency.

        Этот метод может быть полезен, если нужна работа именно
        с моделью, а не со словарями.
        """
        rows = self._db.read_currencies()
        result: list[Currency] = []
        for row in rows:
            currency = Currency(
                num_code=str(row["num_code"]),
                char_code=str(row["char_code"]),
                name=str(row["name"]),
                value=float(row["value"]),
                nominal=int(row["nominal"]),
            )
            result.append(currency)
        return result

    # ---------- Методы для изменения данных ----------

    def create_currency(
        self,
        num_code: str,
        char_code: str,
        name: str,
        value: float,
        nominal: int,
    ) -> int:
        """Создать новую валюту в базе данных.

        Args:
            num_code: Числовой код валюты.
            char_code: Буквенный код валюты (например, "USD").
            name: Название валюты.
            value: Курс валюты.
            nominal: Номинал, к которому относится курс.

        Returns:
            Идентификатор созданной записи в таблице currency.
        """
        # Валидация на уровне модели: создаём объект Currency.
        currency = Currency(
            num_code=num_code,
            char_code=char_code,
            name=name,
            value=value,
            nominal=nominal,
        )
        # Сохраняем данные в базу через контроллер БД.
        currency_id = self._db.create_currency(
            num_code=currency.num_code,
            char_code=currency.char_code,
            name=currency.name,
            value=currency.value,
            nominal=currency.nominal,
        )
        return currency_id

    def update_currency(self, char_code: str, value: float) -> None:
        """Обновить курс одной валюты по её буквенного коду.

        Args:
            char_code: Буквенный код валюты (например, "USD").
            value: Новый курс валюты.
        """
        # Здесь можно добавить простую валидацию.
        if value < 0:
            raise ValueError("Курс валюты не может быть отрицательным")

        updates: dict[str, float] = {char_code: value}
        self._db.update_currencies(updates)

    def update_many(self, updates: Mapping[str, float]) -> None:
        """Обновить курс сразу нескольких валют.

        Args:
            updates: Словарь вида {char_code: value}.
        """
        # Дополнительная проверка: ни одно значение не должно быть отрицательным.
        for code, val in updates.items():
            if val < 0:
                msg = f"Неверное значение курса для {code}: {val}"
                raise ValueError(msg)
        self._db.update_currencies(updates)

    def delete_currency(self, currency_id: int) -> None:
        """Удалить валюту по её идентификатору.

        Args:
            currency_id: Целочисленный идентификатор записи в таблице currency.
        """
        if currency_id <= 0:
            raise ValueError("Идентификатор валюты должен быть положительным")
        self._db.delete_currency(currency_id)

    # ---------- Вспомогательные методы ----------

    def get_char_codes(self) -> list[str]:
        """Вернуть список буквенных кодов всех валют.

        Метод может использоваться, например, для построения формы,
        где пользователь выбирает нужную валюту.
        """
        rows = self._db.read_currencies()
        return [str(row["char_code"]) for row in rows]

    def as_table(self) -> list[tuple[Any, ...]]:
        """Вернуть данные о валютах в виде простых кортежей.

        Такой формат иногда удобен для отладки и вывода в консоль.
        """
        currencies = self.list_currencies()
        table: list[tuple[Any, ...]] = []
        for item in currencies:
            row = (
                item["id"],
                item["num_code"],
                item["char_code"],
                item["name"],
                item["value"],
                item["nominal"],
            )
            table.append(row)
        return table