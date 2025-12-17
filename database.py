import psycopg
from psycopg import OperationalError

from config import DATABASE_PARAMS


def create_database() -> None:
    """Создаёт базу данных, если её ещё нет."""
    try:
        params_without_db = {k: v for k, v in DATABASE_PARAMS.items() if k != "dbname"}
        conn = psycopg.connect(**params_without_db, autocommit=True)
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE {DATABASE_PARAMS['dbname']}")
        conn.close()
        print("База данных успешно создана.")
    except psycopg.errors.DuplicateDatabase:
        print("База данных уже существует — продолжаем работу.")
    except Exception as e:
        print(f"Ошибка при создании базы данных: {e}")
        raise


def create_tables() -> None:
    """Создаёт таблицы employers и vacancies с суррогатными первичными ключами."""
    conn = psycopg.connect(**DATABASE_PARAMS)
    with conn:
        with conn.cursor() as cur:
            # Таблица работодателей
            cur.execute("""
                CREATE TABLE IF NOT EXISTS employers (
                    id SERIAL PRIMARY KEY,
                    employer_id VARCHAR(50) NOT NULL UNIQUE,  -- оригинальный ID из hh.ru
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255)
                );
            """)

            # Таблица вакансий
            cur.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    id SERIAL PRIMARY KEY,
                    vacancy_id VARCHAR(50) NOT NULL UNIQUE,   -- оригинальный ID из hh.ru
                    name VARCHAR(255) NOT NULL,
                    employer_id INT REFERENCES employers(id) ON DELETE CASCADE,  -- связь по суррогатному ключу
                    salary_from INTEGER,
                    salary_to INTEGER,
                    currency VARCHAR(10),
                    url VARCHAR(255)
                );
            """)

    conn.close()
    print("Таблицы созданы (с суррогатными первичными ключами).")