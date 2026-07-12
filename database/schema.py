from langchain_community.utilities import SQLDatabase

class DatabaseSchema:

    def __init__(self,db:SQLDatabase):
        self.db=db

    def get_tables(self):
        return self.db.get_usables_table_names()
    
    def get_table_info(self,tables=None):
        return self.db.get_table_info(tables)
    
    def get_dialect(self):
        return self.db.dialect