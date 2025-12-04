"""Модуль с контроллером для рендеринга HTML-страниц."""

from __future__ import annotations

from jinja2 import Environment

from controllers.currencycontroller import CurrencyController


class PagesController:
    """Контроллер для рендеринга страниц приложения.

    Отвечает за выбор нужного шаблона и передачу в него данных.
    Не содержит логики работы с базой данных напрямую.
    """

    def __init__(self, env: Environment, currency_controller: CurrencyController) -> None:
        """Создать контроллер страниц.

        Args:
            env: Объект Jinja2 Environment для загрузки и рендеринга шаблонов.
            currency_controller: Контроллер, который предоставляет данные о валютах.
        """
        self._env: Environment = env
        self._currency_controller: CurrencyController = currency_controller

    def index(self) -> str:
        """Рендеринг главной страницы приложения.

        Шаблон index.html содержит краткое описание приложения
        и ссылки на другие страницы.
        """
        template = self._env.get_template("index.html")
        html = template.render()
        return html

    def author(self) -> str:
        """Рендеринг страницы с информацией об авторе.

        В шаблоне author.html можно указать ФИО студента,
        номер группы и дополнительную информацию.
        """
        template = self._env.get_template("author.html")
        html = template.render()
        return html

    def currencies_page(self) -> str:
        """Рендеринг страницы со списком валют.

        Данные о валютах берутся из CurrencyController и передаются
        в шаблон currencies.html в параметре currencies.
        """
        template = self._env.get_template("currencies.html")
        currencies = self._currency_controller.list_currencies()
        html = template.render(currencies=currencies)
        return html