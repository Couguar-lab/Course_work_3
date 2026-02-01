import requests
from typing import List, Dict
from config import COMPANIES_IDS


class HHAPIHandler:
    """Клиент для работы с публичным API hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def get_employer(self, employer_id: str) -> Dict:
        """Получает данные о работодателе по ID."""
        response = requests.get(f"{self.BASE_URL}/employers/{employer_id}")
        response.raise_for_status()
        return response.json()

    def get_vacancies_by_employer(self, employer_id: str) -> List[Dict]:
        """Получает все вакансии работодателя (с пагинацией)."""
        vacancies = []
        page = 0
        per_page = 100  # Максимум на страницу
        while True:
            params = {
                "employer_id": employer_id,
                "page": page,
                "per_page": per_page,
                "area": 113,  # Россия, чтобы ограничить объём (опционально)
            }
            response = requests.get(f"{self.BASE_URL}/vacancies", params=params)
            response.raise_for_status()
            data = response.json()

            vacancies.extend(data["items"])

            # Если страниц больше нет — выходим
            if page >= data["pages"] - 1:
                break
            page += 1

        return vacancies

    def load_data(self) -> tuple[List[Dict], List[Dict]]:
        """Загружает данные по всем компаниям из config.py."""
        employers = []
        all_vacancies = []

        for emp_id in COMPANIES_IDS:
            print(f"Загружаем данные компании ID: {emp_id}")
            employer = self.get_employer(emp_id)

            employers.append({
                "employer_id": employer["id"],
                "name": employer["name"],
                "url": employer.get("alternate_url")
            })

            vacancies = self.get_vacancies_by_employer(emp_id)
            print(f"   Найдено {len(vacancies)} вакансий")

            for vac in vacancies:
                salary = vac.get("salary")
                all_vacancies.append({
                    "vacancy_id": vac["id"],
                    "name": vac["name"],
                    "employer_id": emp_id,
                    "salary_from": salary["from"] if salary else None,
                    "salary_to": salary["to"] if salary else None,
                    "currency": salary["currency"] if salary else None,
                    "url": vac["alternate_url"]
                })

        print(f"Загрузка завершена: {len(employers)} компаний, {len(all_vacancies)} вакансий")
        return employers, all_vacancies