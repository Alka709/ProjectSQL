from database.service import connect_database
from agent.llm import get_llm
from agent.sql_agent import SQLAgent

def main():
    database_url=input("Database url: ")
    db_manager=connect_database(database_url)
    llm=get_llm()
    agent=SQLAgent(llm,db_manager)

    while True:
        question=input("\nAsk a question: ")

        if question.lower()=="exit":
            break

        response=agent.ask(question)

        print("\nGenerated SQL:\n")
        print(response["sql"])

        print("\nAnswer:\n")
        print(response["answer"])

if __name__=="__main__":
        main()