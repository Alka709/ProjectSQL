from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase

def create_toolkit(db:SQLDatabase,llm):   
    toolkit=SQLDatabaseToolkit(
        db=db,
        llm=llm
    )

    return toolkit