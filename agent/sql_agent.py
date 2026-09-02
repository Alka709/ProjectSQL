from agent.sql_generator import SQLGenerator
from agent.sql_validator import SQLValidator
from agent.sql_executor import SQLExecutor
from agent.answer_generator import AnswerGenerator
from agent.guardrails import GuardrailsManager
from database.exceptions import SQLExecutionError, UnsafeSQLError
from agent.memory import ConversationMemory


from database.manager import DatabaseManager

MAX_REPAIR_ATTEMPTS = 2

class SQLAgent:
    def __init__(
        self,
        llm,
        db_manager: DatabaseManager,
        guardrails: GuardrailsManager | None = None,
    ):
        self.llm = llm
        self.db_manager = db_manager
        self.guardrails = guardrails
        self.memory = ConversationMemory()

        self.generator = SQLGenerator(
            llm,
            db_manager,
            self.memory,
        )

        self.validator = SQLValidator()
        self.executor = SQLExecutor(db_manager)
        self.answer_generator = AnswerGenerator(llm)

    def ask(self, question: str) -> dict:

        # ── Input guardrail ──────────────────────────────────────
        if self.guardrails is not None:
            input_result = self.guardrails.check_input(question)
            if not input_result.is_allowed:
                return {
                    "question": question,
                    "sql": None,
                    "results": None,
                    "answer": input_result.message,
                    "blocked": True,
                }

        # ── SQL generation & execution ───────────────────────────
        sql = self.generator.generate(question)

        dialect = None
        if self.db_manager is not None and self.db_manager.is_connected():
            try:
                dialect = self.db_manager.get_database().dialect
            except Exception:
                dialect = None

        if not self.validator.validate(sql, dialect=dialect):
            raise UnsafeSQLError("Unsafe SQL query detected. The query was blocked.")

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

                if not self.validator.validate(sql, dialect=dialect):
                    raise UnsafeSQLError("Unsafe SQL query detected during repair. The query was blocked.")

        answer = self.answer_generator.generate(
            question=question,
            sql=sql,
            results=results,
        )

        # ── Output guardrail ─────────────────────────────────────
        if self.guardrails is not None:
            output_result = self.guardrails.check_output(answer)
            if not output_result.is_allowed:
                answer = output_result.message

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

