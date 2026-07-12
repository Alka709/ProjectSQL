from collections import deque


class ConversationMemory:
    """
    Stores the previous SQL interactions.
    """

    def __init__(self, max_history: int = 5):
        self.history = deque(maxlen=max_history)

    def add(
        self,
        question: str,
        sql: str,
        answer: str,
    ):
        """
        Store a completed interaction.
        """

        self.history.append(
            {
                "question": question,
                "sql": sql,
                "answer": answer,
            }
        )

    def get_history(self):
        """
        Returns the stored interactions.
        """

        return list(self.history)

    def clear(self):
        """
        Clears the conversation history.
        """

        self.history.clear()

    def is_empty(self):
        return len(self.history) == 0


    def format_history(self) -> str:
        """
        Returns the history formatted for the LLM prompt.
        """

        if self.is_empty():
            return "No previous conversation."

        formatted = []

        for index, item in enumerate(self.history, start=1):

            formatted.append(
                f"""
Conversation {index}

User Question:
{item['question']}

Generated SQL:
{item['sql']}

Assistant Response:
{item['answer']}
"""
            )

        return "\n----------------------------------------\n".join(formatted)