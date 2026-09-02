from sqlalchemy import inspect
from sqlalchemy.engine import Engine

class DatabaseMetadata:
    def __init__(self, engine: Engine):
        self.inspector = inspect(engine)

    def get_tables(self)->list[str]:
        return self.inspector.get_table_names()
    
    def get_columns(self,table_name:str):
        return self.inspector.get_columns(table_name)
    
    def get_primary_key(self,table_name:str):
        return self.inspector.get_pk_constraint(table_name)
    
    def get_foreign_keys(self,table_name:str):
        return self.inspector.get_foreign_keys(table_name)
    
    def get_indexes(self,table_name:str):
        return self.inspector.get_indexes(table_name)
    
    def get_metadata_summary(self)-> str:
        summary=[]

        for table in self.get_tables():
            summary.append(f"Table: {table}")

            for column in self.get_columns(table):
                summary.append(f" -{column['name']} ({column['type']})")


            summary.append("")

        return "\n".join(summary)
