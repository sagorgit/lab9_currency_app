# Лабораторная работа №9  
## CRUD-приложение для отслеживания курсов валют (SQLite + MVC)

*Студент:* Сагор Афсар Уддин
*Группа:* P3123
*Работа выполнена в рамках дисциплины «Программирование на Python»  


## Цель работы

#Цель данной лабораторной работы — разработать учебное веб-приложение, которое:

- реализует операции *CRUD* над сущностью Currency;
- использует базу данных *SQLite в памяти* (:memory:);
- построено по архитектуре *MVC (Model–View–Controller)*;
- применяет *Jinja2* для рендеринга HTML-страниц;
- имеет простой *роутер* на основе HTTPServer;
- покрыто тестами с помощью *unittest* и *unittest.mock*;
- оформлено в соответствии с PEP8, PEP-257 и снабжено аннотациями типов.


## 🗄 Структура базы данных (SQLite in-memory)

# В приложении используются 3 таблицы:

sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE currency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    num_code TEXT NOT NULL,
    char_code TEXT NOT NULL,
    name TEXT NOT NULL,
    value FLOAT,
    nominal INTEGER
);

CREATE TABLE user_currency (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    currency_id INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES user(id),
    FOREIGN KEY(currency_id) REFERENCES currency(id)
);

## Важные моменты:

PRIMARY KEY — уникальный ID строки.

AUTOINCREMENT — автоматическая нумерация записей.

FOREIGN KEY — поддерживает связь many-to-many между пользователями и валютами.

База создаётся в оперативной памяти, что упрощает тестирование и ускоряет работу.

## Модели (Models)

Каждая модель содержит только данные и логику валидации:

✔ Currency

хранит num_code, char_code, name, value, nominal;

проверяет:

char_code → строго 3 символа, всегда UPPERCASE;

value → не может быть отрицательным.



## User

id может быть None (до вставки в базу);

name не может быть пустым.


## UserCurrency

описывает связь user ↔ currency.


Модели не работают с БД напрямую (строго MVC).


## Контроллеры (Controllers)

databasecontroller.py — слой работы с БД

Реализует CRUD:

create_currency(...)

read_currencies()

update_currencies({...})

delete_currency(id)


# Используются параметризованные SQL-запросы, защищающие от SQL-инъекций.


currencycontroller.py — бизнес-логика

Отвечает за:

валидацию данных перед передачей в БД;

преобразование sqlite3.Row → dict или модель;

# методы:

list_currencies()

create_currency()

update_currency()

update_many()

delete_currency()



# Сам контроллер не работает с sqlite3, он вызывает только databasecontroller.



pages.py — отображение (Views)

Использует Jinja2 и шаблоны:

index.html

author.html

currencies.html


# Передаёт в шаблоны данные как обычные словари.

## Маршрутизатор и сервер (myapp.py)

Сервер реализован на основе HTTPServer и BaseHTTPRequestHandler.

# Поддерживаемые маршруты:

Маршрут	Назначение

/	Главная страница
/author	Информация об авторе
/currencies	Таблица валют
/currency/delete?id=X	Удалить валюту
/currency/update?USD=95.5	Обновить курс
/currency/show	Показать данные в консоли


# Запуск сервера

python myapp.py

После запуска открой:

http://localhost:8000/



## Шаблоны (HTML)

Шаблоны оформлены минимально, но достаточно для отображения данных.
Передача переменных осуществляется так:

template.render(currencies=data)


## Тестирование

Тесты находятся в tests/test_currencycontroller.py.

Тестируется:

list_currencies() — возвращает данные из БД (mock);

update_currency() — вызывает update_currencies() с корректными параметрами;

отрицательные значения курса → ValueError;

create_currency() корректно приводит char_code к UPPERCASE.


Запуск тестов:

python -m unittest discover

Пример:

....
----------------------------------------------------------------------
Ran 4 tests in 0.004s
OK


## Качество кода

В работе применены:

PEP8 — форматирование;

PEP-257 — docstring на русском языке;

mypy — аннотации типов (--strict проходит без ошибок);

защита от SQL-инъекций;

Jinja2 autoescape=True.



## Выводы

В ходе выполнения лабораторной работы я:

реализовал CRUD-логику для валют;

создал базу SQLite в памяти и таблицы с внешними ключами;

разделил приложение на уровни MVC;

добавил HTML-шаблоны и рендеринг через Jinja2;

написал собственный роутер на основе http.server;

добавил автотесты с использованием unittest.mock;

следовал требованиям PEP8, PEP-257 и использовал type hints.


Работа помогла понять принципы MVC, работу с SQLite, маршрутизацию GET-запросов
и базовые подходы к тестированию бизнес-логики.
