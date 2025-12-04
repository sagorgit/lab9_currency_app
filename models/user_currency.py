"""Модуль с моделью связи между пользователем и валютой."""

from __future__ import annotations


class UserCurrency:
    """Модель связи 'пользователь — валюта'.

    Класс описывает подписку пользователя на конкретную валюту:
    какие id пользователя и валюты связаны между собой.
    """

    def __init__(
        self,
        user_id: int,
        currency_id: int,
        link_id: int | None = None,
    ) -> None:
        """Создать объект, описывающий связь пользователя и валюты.

        Args:
            user_id: Идентификатор пользователя (user.id).
            currency_id: Идентификатор валюты (currency.id).
            link_id: Идентификатор записи связи в таблице user_currency.
        """
        if user_id <= 0:
            raise ValueError("Идентификатор пользователя должен быть положительным")
        if currency_id <= 0:
            raise ValueError("Идентификатор валюты должен быть положительным")

        self.__id: int | None = link_id
        self.__user_id: int = user_id
        self.__currency_id: int = currency_id

    @property
    def id(self) -> int | None:
        """Вернуть идентификатор связи или None."""
        return self.__id

    @id.setter
    def id(self, value: int) -> None:
        """Установить идентификатор связи."""
        if value <= 0:
            raise ValueError("Идентификатор связи должен быть положительным")
        self.__id = value

    @property
    def user_id(self) -> int:
        """Вернуть идентификатор пользователя."""
        return self.__user_id

    @property
    def currency_id(self) -> int:
        """Вернуть идентификатор валюты."""
        return self.__currency_id

    def __repr__(self) -> str:
        """Вернуть строковое представление связи для отладки."""
        return (
            f"UserCurrency(id={self.__id!r}, "
            f"user_id={self.__user_id!r}, "
            f"currency_id={self.__currency_id!r})"
        )