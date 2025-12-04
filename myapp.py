"""Главный модуль приложения для лабораторной работы № 9.

Здесь происходит инициализация:
- базы данных SQLite (в памяти),
- контроллеров бизнес-логики,
- системы шаблонов Jinja2,
а также запуск простого HTTP-сервера с обработкой маршрутов.
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from jinja2 import Environment, FileSystemLoader

from controllers.currencycontroller import CurrencyController
from controllers.databasecontroller import CurrencyRatesCRUD
from controllers.pages import PagesController


# ---------- Инициализация общих объектов приложения ----------

# Контроллер работы с базой данных
DB_CONTROLLER = CurrencyRatesCRUD()

# Контроллер бизнес-логики для валют
CURRENCY_CONTROLLER = CurrencyController(DB_CONTROLLER)

# Jinja2 Environment: шаблоны находятся в папке "templates"
JINJA_ENV = Environment(loader=FileSystemLoader("templates"), autoescape=True)

# Контроллер для рендеринга страниц
PAGES_CONTROLLER = PagesController(JINJA_ENV, CURRENCY_CONTROLLER)


class AppRequestHandler(BaseHTTPRequestHandler):
    """Класс обработчика HTTP-запросов для нашего приложения.

    Обрабатывает только GET-запросы и реализует простую маршрутизацию:
    - "/"               — главная страница;
    - "/author"         — страница с информацией об авторе;
    - "/currencies"     — список валют;
    - "/currency/delete" — удаление валюты по id;
    - "/currency/update" — обновление курса валюты;
    - "/currency/show"   — вывод валют в консоль (для отладки).
    """

    # ---------- Основной метод обработки GET-запросов ----------

    def do_GET(self) -> None:
        """Обработать входящий GET-запрос.

        Метод разбирает URL, определяет маршрут и вызывает
        соответствующий метод контроллера страниц или бизнес-логики.
        """
        parsed_url = urlparse(self.path)
        path: str = parsed_url.path
        query_params = parse_qs(parsed_url.query)

        try:
            if path == "/":
                self._handle_index()
            elif path == "/author":
                self._handle_author()
            elif path == "/currencies":
                self._handle_currencies()
            elif path == "/currency/delete":
                self._handle_currency_delete(query_params)
            elif path == "/currency/update":
                self._handle_currency_update(query_params)
            elif path == "/currency/show":
                self._handle_currency_show()
            else:
                self.send_error(404, "Страница не найдена")
        except Exception as exc:  # pylint: disable=broad-except
            # Простейшая обработка ошибок: возвращаем 500 и текст ошибки.
            message = f"Внутренняя ошибка сервера: {exc}"
            self._send_html(message, status=500)

    # ---------- Обработчики отдельных маршрутов ----------

    def _handle_index(self) -> None:
        """Обработать запрос к главной странице '/'."""
        html = PAGES_CONTROLLER.index()
        self._send_html(html)

    def _handle_author(self) -> None:
        """Обработать запрос к странице '/author'."""
        html = PAGES_CONTROLLER.author()
        self._send_html(html)

    def _handle_currencies(self) -> None:
        """Обработать запрос к странице '/currencies'."""
        html = PAGES_CONTROLLER.currencies_page()
        self._send_html(html)

    def _handle_currency_delete(self, query_params: dict[str, list[str]]) -> None:
        """Обработать удаление валюты по маршруту '/currency/delete'.

        Ожидается параметр строки запроса:
            id: идентификатор валюты, которую нужно удалить.
        Пример: /currency/delete?id=1
        """
        id_values = query_params.get("id")
        if not id_values:
            self._send_html("Параметр id обязателен", status=400)
            return

        try:
            currency_id = int(id_values[0])
        except ValueError:
            self._send_html("Параметр id должен быть целым числом", status=400)
            return

        CURRENCY_CONTROLLER.delete_currency(currency_id)
        self._redirect("/currencies")

    def _handle_currency_update(self, query_params: dict[str, list[str]]) -> None:
        """Обработать обновление курса по маршруту '/currency/update'.

        Ожидается, что в строке запроса будут пары вида:
            /currency/update?USD=95.5&EUR=100.1

        Где имя параметра — это буквенный код валюты,
        а значение — новый курс.
        """
        if not query_params:
            self._send_html("Не переданы параметры для обновления", status=400)
            return

        for char_code, values in query_params.items():
            if not values:
                continue
            try:
                new_value = float(values[0])
            except ValueError:
                message = f"Неверное значение курса для {char_code!r}"
                self._send_html(message, status=400)
                return

            # Обновляем курс одной валюты.
            CURRENCY_CONTROLLER.update_currency(char_code.upper(), new_value)

        self._redirect("/currencies")

    def _handle_currency_show(self) -> None:
        """Обработать маршрут '/currency/show'.

        Данный маршрут используется только для отладки.
        Данные о валютах выводятся в консоль сервера,
        а пользователь перенаправляется на страницу '/currencies'.
        """
        table = CURRENCY_CONTROLLER.as_table()
        print("Текущее состояние таблицы currency:")
        for row in table:
            print(row)

        self._redirect("/currencies")

    # ---------- Вспомогательные методы ----------

    def _send_html(self, html: str, status: int = 200) -> None:
        """Отправить HTML-ответ клиенту.

        Args:
            html: Содержимое HTML-документа.
            status: Код статуса HTTP (по умолчанию 200 OK).
        """
        body: bytes = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _redirect(self, location: str) -> None:
        """Отправить перенаправление (HTTP 302) на указанный URL.

        Args:
            location: Путь, на который нужно перенаправить клиента.
        """
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    # Отключаем лишний лог в консоль (по желанию)
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        """Переопределённый метод логирования.

        По умолчанию BaseHTTPRequestHandler пишет много служебной
        информации в консоль. Здесь мы можем это отключить или упростить.
        """
        # Раскомментируйте следующую строку, если нужен минимальный лог:
        # print(f"[LOG] {self.address_string()} - {format % args}")
        return


def run_server() -> None:
    """Запустить HTTP-сервер на localhost:8000."""
    server_address = ("localhost", 8000)
    httpd = HTTPServer(server_address, AppRequestHandler)
    print("Сервер запущен: http://localhost:8000")
    print("Нажмите Ctrl+C для остановки.")
    httpd.serve_forever()


if __name__ == "__main__":
    run_server()