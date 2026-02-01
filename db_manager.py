from typing import Dict, List

import psycopg
from psycopg.rows import dict_row

from config import DATABASE_PARAMS


class DBManager:
    """Класс для работы с данными в БД PostgreSQL."""

    def __init__(self) -> None:
        self.conn = psycopg.connect(**DATABASE_PARAMS)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.conn.close()

    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """Выполняет запрос и возвращает результат."""
        with self.conn.cursor(row_factory=dict_row) as cur:
            cur.execute(query, params)
            return cur.fetchall() if cur.description else []

    def get_companies_and_vacancies_count(self) -> List[Dict]:
        """Список компаний и количество вакансий у каждой."""
        query = """
            SELECT e.name AS company_name, COUNT(v.id) AS vacancies_count
            FROM employers e
            LEFT JOIN vacancies v ON v.employer_id = e.id
            GROUP BY e.name
            ORDER BY vacancies_count DESC;
        """
        return self.execute_query(query)

    def get_all_vacancies(self) -> List[Dict]:
        """Все вакансии с компанией, названием, зарплатой и ссылкой."""
        query = """
            SELECT e.name AS company_name, v.name AS vacancy_name,
                   v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id;
        """
        return self.execute_query(query)

    def get_avg_salary(self) -> float:
        """Средняя зарплата по вакансиям (по from, где доступно)."""
        query = "SELECT AVG(salary_from) AS avg_salary FROM vacancies WHERE salary_from IS NOT NULL;"
        result = self.execute_query(query)
        return result[0]["avg_salary"] if result else 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict]:
        """Вакансии с зарплатой выше средней."""
        avg_query = """
            SELECT AVG(salary_from) AS avg_salary 
            FROM vacancies 
            WHERE salary_from IS NOT NULL;
        """
        result = self.execute_query(avg_query)

        # Безопасно получаем среднюю зарплату
        avg_salary = 0.0
        if result and result[0]["avg_salary"] is not None:
            avg_salary = float(result[0]["avg_salary"])

        if avg_salary == 0:
            print("Нет вакансий с указанной зарплатой 'от' — выводить нечего.")
            return []

        query = """
            SELECT e.name AS company_name, v.name AS vacancy_name,
                   v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE v.salary_from > %s;
        """
        return self.execute_query(query, (avg_salary,))

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict]:
        """Вакансии, содержащие ключевое слово в названии."""
        query = """
            SELECT e.name AS company_name, v.name AS vacancy_name,
                   v.salary_from, v.salary_to, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE LOWER(v.name) LIKE %s;
        """
        return self.execute_query(query, (f"%{keyword.lower()}%",))