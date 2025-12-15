from typing import List

# Список не менее 10 популярных компаний (ID взяты из публичных данных hh.ru API)
COMPANIES_IDS: List[str] = [
    "80",  # Сбер
    "3529",  # Яндекс
    "39305",  # Тинькофф
    "78638",  # VK
    "2180",  # Ozon
    "2324020",  # Wildberries
    "906557",  # Avito
    "4181",  # Альфа-Банк
    "87021",  # Ростелеком
    "733",  # Газпром нефть
]

# Параметры БД — пароль теперь здесь (только цифры и латинские буквы!)
DATABASE_PARAMS = {
    "dbname": "hh_vacancies_db",
    "user": "postgres",
    "password": "4u7rtxxhar",  # Замените на ваш реальный пароль от postgres!
    "host": "localhost",
    "port": "5433",
}
