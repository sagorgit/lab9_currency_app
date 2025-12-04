"""Модуль с юнит-тестами для контроллера CurrencyController."""

from __future__ import annotations

import unittest
from typing import Any
from unittest.mock import MagicMock

from controllers.currencycontroller import CurrencyController
from controllers.databasecontroller import CurrencyRatesCRUD


class TestCurrencyController(unittest.TestCase):
    """Набор тестов для проверки логики CurrencyController."""

    def setUp(self) -> None:
        """Подготовить общий mock-объект для тестов.

        Вместо настоящего контроллера базы данных используем MagicMock.
        Это позволяет изолировать бизнес-логику от SQLite.
        """
        db_mock: MagicMock = MagicMock(spec=CurrencyRatesCRUD)
        self.db_mock: MagicMock = db_mock
        self.controller = CurrencyController(self.db_mock)  # type: ignore[arg-type]

    def test_list_currencies_returns_data_from_db(self) -> None:
        """Метод list_currencies должен возвращать данные из БД.

        В этом тесте мы подготавливаем фейковые данные в mock-объекте
        и проверяем, что контроллер корректно их возвращает.
        """
        fake_rows: list[dict[str, Any]] = [
            {"id": 1, "char_code": "USD", "value": 90.0, "num_code": "840", "name": "Доллар США", "nominal": 1},
            {"id": 2, "char_code": "EUR", "value": 91.0, "num_code": "978", "name": "Евро", "nominal": 1},
        ]
        # _db.read_currencies() вернёт список словарей,
        # который MagicMock воспринимает как результат вызова.
        self.db_mock.read_currencies.return_value = fake_rows

        result = self.controller.list_currencies()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["char_code"], "USD")
        self.db_mock.read_currencies.assert_called_once()

    def test_update_currency_calls_db_with_correct_params(self) -> None:
        """Метод update_currency должен вызывать update_currencies в БД.

        Проверяем, что контроллер формирует словарь вида {"USD": 95.0}
        и передаёт его в метод update_currencies у объекта БД.
        """
        self.controller.update_currency("USD", 95.0)

        self.db_mock.update_currencies.assert_called_once_with({"USD": 95.0})

    def test_update_currency_raises_on_negative_value(self) -> None:
        """Метод update_currency должен отклонять отрицательный курс.

        Если передать отрицательное значение курса, контроллер
        должен выбросить исключение ValueError.
        """
        with self.assertRaises(ValueError):
            self.controller.update_currency("USD", -1.0)

    def test_create_currency_uses_model_validation(self) -> None:
        """Метод create_currency должен вызывать create_currency у БД.

        Мы проверяем, что контроллер передаёт в БД уже
        провалидированные данные.
        """
        # Настроим возвращаемое значение для create_currency
        self.db_mock.create_currency.return_value = 10

        new_id = self.controller.create_currency(
            num_code="840",
            char_code="usd",
            name="Доллар США",
            value=100.0,
            nominal=1,
        )

        # Код валюты должен быть приведён к верхнему регистру моделью Currency.
        self.db_mock.create_currency.assert_called_once_with(
            num_code="840",
            char_code="USD",
            name="Доллар США",
            value=100.0,
            nominal=1,
        )
        self.assertEqual(new_id, 10)


if __name__ == "__main__":
    unittest.main()