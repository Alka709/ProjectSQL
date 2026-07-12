from database.manager import DatabaseManager


def connect_database(database_url: str) -> DatabaseManager:
    manager = DatabaseManager()
    manager.connect(database_url)

    return manager