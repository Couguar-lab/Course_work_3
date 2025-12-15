import psycopg  # Изменено: psycopg вместо psycopg2
from psycopg import OperationalError

from config import DATABASE_PARAMS


def create_database() -> None:
    """Создаёт базу данных, если её нет."""
    try:
        # Подключение без dbname (для создания БД)
        params_without_db = {k: v for k, v in DATABASE_PARAMS.items() if k != "dbname"}
        conn = psycopg.connect(
            **params_without_db, autocommit=True
        )  # autocommit для CREATE
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE {DATABASE_PARAMS['dbname']}")
        conn.close()
        print("База данных создана.")
    except OperationalError as e:
        if "already exists" in str(e):
            print("База данных уже существует.")
        else:
            raise


def create_tables() -> None:
    """Создаёт таблицы employers и vacancies."""
    conn = psycopg.connect(**DATABASE_PARAMS)
    with conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id VARCHAR PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(255)
                );
            """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id VARCHAR PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    employer_id VARCHAR REFERENCES employers(employer_id),
                    salary_from INTEGER,
                    salary_to INTEGER,
                    currency VARCHAR(10),
                    url VARCHAR(255)
                );
            """
            )
    conn.close()
    print("Таблицы созданы.")
