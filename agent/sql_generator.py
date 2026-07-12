import re
from database.manager import DatabaseManager
from agent.prompts import (SQL_GENERATION_PROMPT,SQL_REPAIR_PROMPT)


class SQLGenerator:
    def __init__(self,llm,manager:DatabaseManager,memory):
        self.llm=llm
        self.manager=manager
        self.memory = memory

    def generate(self,question: str)-> str:
        db=self.manager.get_database()
        schema=db.get_table_info()
        dialect=db.dialect
        conversation_history = self.memory.format_history()

        prompt = f"""
        {SQL_GENERATION_PROMPT}

        Previous Conversation:

        {conversation_history}

        Database Dialect:
        {dialect}

        Database Schema:
        {schema}

        User Question:
        {question}

        SQL:
        """

        response=self.llm.invoke(prompt)
        sql=self._clean_sql(response.content)

        return sql

    def _clean_sql(self,sql:str)-> str:
        #removes markdown formatting from llm output

        sql=sql.strip()
        sql=re.sub(r"^```sql","",sql,flags=re.IGNORECASE)
        sql=re.sub(r"^```","",sql)
        sql=re.sub(r"```$","",sql)

        return sql.strip()
    
    def repair(self,question: str, previous_sql: str,error: str)->str:
        db=self.manager.get_database()
        dialect=db.dialect
        metadata=self.manager.get_metadata()
        metadata_summary=metadata.get_metadata_summary()
        prompt=f"""
    {SQL_REPAIR_PROMPT}

    Database Dialect:
    {dialect}

    Database Metadata:
    {metadata_summary}

    Original Question:
    {question}

    Previous SQL:
    {previous_sql}

    Database Error:
    {error}

    Corrected SQL:
    """
        response=self.llm.invoke(prompt)
        return self._clean_sql(response.content)