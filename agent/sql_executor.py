from sqlalchemy import text
from database.manager import DatabaseManager
from database.exceptions import SQLExecutionError

class SQLExecutor:
    def __init__(self, manager: DatabaseManager):
        self.manager=manager

    def execute(self,sql: str):
        engine=self.manager.get_engine()

        try:
            with engine.connect() as connection:
                result=connection.execute(text(sql))
                rows=result.fetchall()
                columns=result.keys()

            return{
                "columns": list(columns),
                "rows":[list(row) for row in rows]
            }
        
        except Exception as e:
            raise SQLExecutionError(str(e))


class SQLExecutor:
    def __init__(self,manager:DatabaseManager):
        self.manager=manager

    def execute(self,sql: str):
        engine=self.manager.get_engine()

        with engine.connect() as connection:
            result=connection.execute(text(sql))
            rows=result.fetchall()
            columns=result.keys()

        return{
            "columns":list(columns),
            "rows":[list(row) for row in rows]
        }