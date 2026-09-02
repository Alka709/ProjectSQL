import json
from agent.prompts import ANSWER_GENERATION_PROMPT

class AnswerGenerator:
    def __init__(self,llm):
        self.llm=llm
    
    def generate(
            self,
            question: str,
            sql: str,
            results: dict,
    )-> str:
        prompt=f"""
{ANSWER_GENERATION_PROMPT}

User Question:
{question}

Executed SQL:
{sql}

Query Results:
{json.dumps(results, indent=2, default=str)}

Answer:
"""
        
        response = self.llm.invoke(prompt)
        content = response.content if isinstance(response.content, str) else str(response.content)
        return content.strip()