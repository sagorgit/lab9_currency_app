"""Модуль для работы с базой данных SQLite в памяти.

Здесь описан контроллер, который создаёт соединение с базой данных,
инициализирует таблицы и предоставляет базовые операции CRUD
для сущности currency.
"""

from __future__ import annotations

import sqlite3
from typing import Any, Mapping


class CurrencyRatesCRUD:
    """Контроллер для работы с курсами валют в базе SQLite.

    Экземпляр этого класса создаёт соединение с базой данных,
    создаёт необходимые таблицы (user, currency, user_currency)
    и предоставляет методы для создания, чтения, обновления
    и удаления записей о валютах.
    """

    def __init__(self) -> None:
        """Инициализировать соединение с базой данных в памяти.

        Создаётся подключение к базе данных SQLite в памяти (:memory:),
        включается использование строкового представления (row_factory),
        создаются таблицы и заполняются начальными данными.
        """
        # Соединение с БД в памяти
        self.conn: sqlite3.Connection = sqlite3.connect(":memory:")
        # Позволяет обращаться к колонкам по имени: row["char_code"]
        self.conn.row_factory = sqlite3.Row
        # Включаем поддержку внешних ключей
        self.conn.execute("PRAGMA foreign_keys = ON;")

        self.cursor: sqlite3.Cursor = self.conn.cursor()

        self._create_tables()
        self._insert_initial_data()

    def _create_tables(self) -> None:
        """Создать таблицы user, currency и user_currency.

        Таблица user хранит сведения о пользователях.
        Таблица currency хранит сведения о валютах.
        Таблица user_currency связывает пользователей и валюты
        отношением многие-ко-многим через внешние ключи.
        """
        self.cursor.execute(
            """
            CREATE TABLE user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            );
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE currency (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                num_code TEXT NOT NULL,
                char_code TEXT NOT NULL,
                name TEXT NOT NULL,
                value REAL,
                nominal INTEGER
            );
            """
        )

        self.cursor.execute(
            """
            CREATE TABLE user_currency (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                currency_id INTEGER NOT NULL,
                FOREIGN KEY(user_id) REFERENCES user(id),
                FOREIGN KEY(currency_id) REFERENCES currency(id)
            );
            """
        )

        self.conn.commit()

    def _insert_initial_data(self) -> None:
        """Заполнить таблицы начальными тестовыми данными.

        Добавляет нескольких пользователей и несколько валют,
        чтобы интерфейс приложения сразу отображал информацию.
        """
        users_data: list[dict[str, str]] = [
            {"name": "Ivan"},
            {"name": "Petr"},
        ]
        self.cursor.executemany(
            "INSERT INTO user(name) VALUES(:name);",
            users_data,
        )

        currencies_data: list[dict[str, Any]] = [
            {
                "num_code": "840",
                "char_code": "USD",
                "name": "Доллар США",
                "value": 90.0,
                "nominal": 1,
            },
            {
                "num_code": "978",
                "char_code": "EUR",
                "name": "Евро",
                "value": 91.0,
                "nominal": 1,
            },
        ]

        sql = (
            "INSERT INTO currency("
            "num_code, char_code, name, value, nominal"
            ") VALUES(:num_code, :char_code, :name, :value, :nominal);"
        )
        self.cursor.executemany(sql, currencies_data)
        self.conn.commit()

    # ------------ CRUD для currency ------------

    def create_currency(
        self,
        num_code: str,
        char_code: str,
        name: str,
        value: float,
        nominal: int,
    ) -> int:
        """Создать новую валюту в таблице currency.

        Args:
            num_code: Числовой код валюты (например, "840").
            char_code: Буквенный код валюты (например, "USD").
            name: Полное название валюты.
            value: Текущий курс валюты.
            nominal: Номинал, к которому относится курс.

        Returns:
            Целочисленный идентификатор (id) созданной записи.
        """
        sql = (
            "INSERT INTO currency("
            "num_code, char_code, name, value, nominal"
            ") VALUES(?, ?, ?, ?, ?);"
        )
        self.cursor.execute(
            sql,
            (num_code, char_code, name, value, nominal),
        )
        self.conn.commit()

        last_id = self.cursor.lastrowid
        # Pylance/mypy: lastrowid имеет тип int | None, поэтому делаем проверку.
        if last_id is None:
            raise RuntimeError(
                "Не удалось получить id созданной валюты из базы данных."
            )

        return int(last_id)

    def read_currencies(self) -> list[sqlite3.Row]:
        """Прочитать все валюты из таблицы currency.

        Returns:
            Список объектов sqlite3.Row, где каждая строка
            представляет одну запись о валюте.
        """
        sql = "SELECT * FROM currency;"
        self.cursor.execute(sql)
        rows: list[sqlite3.Row] = list(self.cursor.fetchall())
        return rows

    def update_currencies(self, updates: Mapping[str, float]) -> None:
        """Обновить курс одной или нескольких валют по их CharCode.

        Args:
            updates: Словарь вида {char_code: value}, в котором
                ключ — буквенный код валюты (например, "USD"),
                значение — новый курс (float).
        """
        sql = "UPDATE currency SET value = ? WHERE char_code = ?;"
        for char_code, value in updates.items():
            self.cursor.execute(sql, (value, char_code))
        self.conn.commit()

    def delete_currency(self, currency_id: int) -> None:
        """Удалить валюту по её идентификатору.

        Args:
            currency_id: Целочисленный идентификатор записи в таблице currency.
        """
        sql = "DELETE FROM currency WHERE id = ?;"
        self.cursor.execute(sql, (currency_id,))
        self.conn.commit()