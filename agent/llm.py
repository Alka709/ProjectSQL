import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

class PatchedChatGoogleGenerativeAI(ChatGoogleGenerativeAI):
    """
    Subclass of ChatGoogleGenerativeAI that intercepts the 'bind' method
    to rename 'max_tokens' to 'max_output_tokens', resolving Pydantic
    validation errors in newer google-genai SDK versions.
    """
    def bind(self, **kwargs):
        if "max_tokens" in kwargs:
            kwargs["max_output_tokens"] = kwargs.pop("max_tokens")
        return super().bind(**kwargs)

def get_llm():
    return PatchedChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
    )