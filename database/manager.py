from sqlalchemy import text
from sqlalchemy.engine import Engine
from langchain_community.utilities import SQLDatabase


from .connection import create_database_engine
from .exceptions import DatabaseConnectionError
from .validator import validate_database_url
from .metadata import DatabaseMetadata
from .schema import DatabaseSchema


class DatabaseManager:
    def __init__(self):
        self.engine: Engine|None=None
        self.db: SQLDatabase |None=None
        self.database_url:str |None=None
        self.metadata=None
        self.schema=None

    def connect(self,database_url:str)-> SQLDatabase:
        validate_database_url(database_url) #validate url
        
        engine=create_database_engine(database_url)

        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))

        except Exception as e:
            raise DatabaseConnectionError(f"Failed to connect: {e}")
        
        
        self.engine=engine
        self.db=SQLDatabase(engine)
        self.metadata=DatabaseMetadata(engine)
        self.schema=DatabaseSchema(self.db)
        self.database_url=database_url

        return self.db
    
    def disconnect(self):
        if self.engine:
            self.engine.dispose()

        self.engine=None
        self.db=None
        self.database_url=None

    def is_connected(self)-> bool:
        return self.engine is not None and self.db is not None
    
    def get_engine(self)->Engine:
        if self.engine is None:
            raise DatabaseConnectionError("no connection established.")
        
        return self.engine
    
    def get_database(self)-> SQLDatabase:
        if self.db is None:
            raise DatabaseConnectionError("No database connected")
        return self.db
    
    def get_metadata(self)->DatabaseMetadata:
        if self.metadata is None:
            raise DatabaseConnectionError("No database connected")
        return self.metadata
    
    def get_schema(self)->DatabaseSchema:
        if self.schema is None:
            raise DatabaseConnectionError("No database connected")
        return self.schema

