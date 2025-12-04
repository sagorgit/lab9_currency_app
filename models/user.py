"""Модуль с моделью пользователя приложения."""

from __future__ import annotations


class User:
    """Модель пользователя, подписанного на курсы валют.

    Пользователь имеет уникальный идентификатор и имя.
    Идентификатор может быть None до тех пор, пока объект
    не будет сохранён в базу данных.
    """

    def __init__(self, name: str, user_id: int | None = None) -> None:
        """Создать объект пользователя.

        Args:
            name: Имя пользователя.
            user_id: Идентификатор пользователя в базе данных.
                По умолчанию None, так как id обычно назначается БД.
        """
        self.__id: int | None = user_id
        self.__name: str = name

    @property
    def id(self) -> int | None:
        """Вернуть идентификатор пользователя или None."""
        return self.__id

    @id.setter
    def id(self, value: int) -> None:
        """Установить идентификатор пользователя.

        Обычно вызывается после сохранения пользователя в базу данных.
        """
        if value <= 0:
            raise ValueError("Идентификатор пользователя должен быть положительным")
        self.__id = value

    @property
    def name(self) -> str:
        """Вернуть имя пользователя."""
        return self.__name

    @name.setter
    def name(self, value: str) -> None:
        """Установить имя пользователя с простой проверкой.

        Имя не должно быть пустой строкой.
        """
        if not value.strip():
            raise ValueError("Имя пользователя не может быть пустым")
        self.__name = value

    def __repr__(self) -> str:
        """Вернуть строковое представление пользователя для отладки."""
        return f"User(id={self.__id!r}, name={self.__name!r})"