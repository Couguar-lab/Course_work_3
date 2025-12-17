import psycopg

from config import DATABASE_PARAMS


def fill_database(employers: list, vacancies: list) -> None:
    """Заполняет таблицы данными."""
    conn = psycopg.connect(**DATABASE_PARAMS)
    with conn:
        with conn.cursor() as cur:
            # Вставляем работодателей — получаем их суррогатный id
            employer_id_map = {}  # hh_id → внутренний id
            for emp in employers:
                cur.execute("""
                    INSERT INTO employers (employer_id, name, url)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (employer_id) DO UPDATE
                    SET name = EXCLUDED.name, url = EXCLUDED.url
                    RETURNING id;
                """, (emp["employer_id"], emp["name"], emp["url"]))
                internal_id = cur.fetchone()[0]
                employer_id_map[emp["employer_id"]] = internal_id

            # Вставляем вакансии, используя внутренний id компании
            for vac in vacancies:
                internal_employer_id = employer_id_map[vac["employer_id"]]
                cur.execute("""
                    INSERT INTO vacancies (vacancy_id, name, employer_id, salary_from, salary_to, currency, url)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vacancy_id) DO NOTHING;
                """, (
                    vac["vacancy_id"],
                    vac["name"],
                    internal_employer_id,  # ← вот здесь теперь INT
                    vac["salary_from"],
                    vac["salary_to"],
                    vac["currency"],
                    vac["url"]
                ))
    conn.close()
    print("Данные загружены в БД.")


def user_interface(db_manager):
    """Простой текстовый интерфейс."""
    while True:
        print("\nМеню:")
        print("1. Компании и количество вакансий")
        print("2. Все вакансии")
        print("3. Средняя зарплата")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Вакансии по ключевому слову")
        print("0. Выход")
        choice = input("Выберите опцию: ")
        if choice == "1":
            for row in db_manager.get_companies_and_vacancies_count():
                print(f"{row['company_name']}: {row['vacancies_count']} вакансий")
        elif choice == "2":
            for row in db_manager.get_all_vacancies():
                salary = f"{row['salary_from'] or '?'} - {row['salary_to'] or '?'} {row['currency'] or ''}"
                print(
                    f"{row['company_name']} | {row['vacancy_name']} | {salary} | {row['url']}"
                )
        elif choice == "3":
            print(f"Средняя зарплата: {db_manager.get_avg_salary():.2f} RUB")
        elif choice == "4":
            vacancies = db_manager.get_vacancies_with_higher_salary()
            if not vacancies:
                print("Нет вакансий с зарплатой выше средней (или нет данных о зарплате).")
            else:
                for row in vacancies:
                    salary = f"{row['salary_from']} - {row['salary_to'] or '?'}"
                    print(f"{row['company_name']} | {row['vacancy_name']} | {salary} | {row['url']}")
        elif choice == "5":
            keyword = input("Введите слово: ")
            for row in db_manager.get_vacancies_with_keyword(keyword):
                salary = f"{row['salary_from'] or '?'} - {row['salary_to'] or '?'}"
                print(
                    f"{row['company_name']} | {row['vacancy_name']} | {salary} | {row['url']}"
                )
        elif choice == "0":
            break
