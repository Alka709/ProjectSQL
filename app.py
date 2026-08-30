from database.service import connect_database
from agent.llm import get_llm
from agent.sql_agent import SQLAgent
from agent.guardrails import GuardrailsManager

def main():
    database_url=input("Database url: ")
    db_manager=connect_database(database_url)
    llm=get_llm()

    # Initialise NeMo Guardrails (fails gracefully if unavailable)
    guardrails = GuardrailsManager(llm=llm)

    agent=SQLAgent(llm, db_manager, guardrails=guardrails)

    while True:
        question=input("\nAsk a question: ")

        if question.lower()=="exit":
            break

        response=agent.ask(question)

        # If the input was blocked, show only the refusal message
        if response.get("blocked"):
            print("\n" + response["answer"])
            continue

        print("\nGenerated SQL:\n")
        print(response["sql"])

        print("\nAnswer:\n")
        print(response["answer"])

if __name__=="__main__":
        main()