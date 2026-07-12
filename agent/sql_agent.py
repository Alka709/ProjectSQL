from agent.sql_generator import SQLGenerator
from agent.sql_validator import SQLValidator
from agent.sql_executor import SQLExecutor
from agent.answer_generator import AnswerGenerator
from database.exceptions import SQLExecutionError
from agent.memory import ConversationMemory


from database.manager import DatabaseManager

MAX_REPAIR_ATTEMPTS = 2

class SQLAgent:
    def __init__(self,llm,db_manager: DatabaseManager):
        self.llm=llm
        self.db_manager=db_manager
        self.memory = ConversationMemory()

        self.generator = SQLGenerator(
            llm,
            db_manager,
            self.memory,
        )

        self.validator=SQLValidator()
        self.executor=SQLExecutor(db_manager)
        self.answer_generator=AnswerGenerator(llm)

    # def ask(self,question: str)-> dict:
    #     sql=self.generator.generate(question)

    #     if not self.validator.validate(sql):
    #         raise ValueError("Unsafe SQL Generated")
        
    #     results=self.executor.execute(sql)

    #     answer=self.answer_generator.generate(
    #         question=question,
    #         sql=sql,
    #         results=results
    #     )

    #     return{
    #         "question":question,
    #         "sql":sql,
    #         "results":results,
    #         "answer":answer
    #     }

    def ask(self, question: str) -> dict:

        sql = self.generator.generate(question)

        if not self.validator.validate(sql):
            raise ValueError("Unsafe SQL generated.")

        attempt = 0

        while attempt < MAX_REPAIR_ATTEMPTS:

            try:

                results = self.executor.execute(sql)

                break

            except SQLExecutionError as error:

                attempt += 1

                if attempt == MAX_REPAIR_ATTEMPTS:
                    raise

                sql = self.generator.repair(
                    question=question,
                    previous_sql=sql,
                    error=str(error),
                )

                if not self.validator.validate(sql):
                    raise ValueError("Unsafe SQL generated during repair.")

        answer = self.answer_generator.generate(
            question=question,
            sql=sql,
            results=results,
        )

        self.memory.add(
            question=question,
            sql=sql,
            answer=answer,
        )

        return {
            "question": question,
            "sql": sql,
            "results": results,
            "answer": answer,
        }

