from database.service import connect_database
from database.exceptions import (
    DatabaseConnectionError,
    InvalidDatabaseURLError,
    UnsupportedDatabaseError,
    SQLExecutionError,
    UnsafeSQLError,
)
from agent.llm import get_llm
from agent.sql_agent import SQLAgent
from agent.guardrails import GuardrailsManager


def get_database_manager():
    while True:
        try:
            database_url = input("Database url: ").strip()
            if not database_url:
                continue
            if database_url.lower() == "exit":
                return None
            return connect_database(database_url)
        except (
            InvalidDatabaseURLError,
            UnsupportedDatabaseError,
            DatabaseConnectionError,
        ) as e:
            print(f"\n❌ Database connection error: {e}\n")
        except Exception as e:
            print(f"\n❌ Unexpected error connecting to database: {e}\n")


def main():
    try:
        db_manager = get_database_manager()
        if db_manager is None:
            return

        llm = get_llm()

        # Initialise NeMo Guardrails (fails gracefully if unavailable)
        guardrails = GuardrailsManager(llm=llm)

        agent = SQLAgent(llm, db_manager, guardrails=guardrails)

        while True:
            try:
                question = input("\nAsk a question: ").strip()

                if not question:
                    continue

                if question.lower() == "exit":
                    break

                response = agent.ask(question)

                # If the input was blocked, show only the refusal message
                if response.get("blocked"):
                    print("\n" + response["answer"])
                    continue

                print("\nGenerated SQL:\n")
                print(response["sql"])

                print("\nAnswer:\n")
                print(response["answer"])

            except UnsafeSQLError:
                print("\n❌ Unsafe SQL query detected. The query was blocked.")
            except ValueError as e:
                if "unsafe" in str(e).lower():
                    print("\n❌ Unsafe SQL query detected. The query was blocked.")
                else:
                    print(f"\n❌ Error: {e}")
            except SQLExecutionError as e:
                print(f"\n❌ Database execution error: {e}")
            except Exception as e:
                print(f"\n❌ An error occurred: {e}")

    except (KeyboardInterrupt, EOFError):
        print("\n\nExiting. Goodbye!")


if __name__ == "__main__":
    main()
