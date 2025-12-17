from database import create_database, create_tables
from api_handler import HHAPIHandler
from utils import fill_database, user_interface
from db_manager import DBManager


def main():
    create_database()
    create_tables()

    handler = HHAPIHandler()
    employers, vacancies = handler.load_data()
    fill_database(employers, vacancies)

    with DBManager() as db:
        user_interface(db)


if __name__ == "__main__":
    main()