from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.llms import Ollama
from ..config import settings

class LLMProvider:
    """
    LLM factory (Gemini / Llama 3 via Ollama).
    """

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()

    def get_llm(self):
        if self.provider == "gemini":
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY is not set")
            return ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0,
                convert_system_message_to_human=True
            )
        elif self.provider == "ollama":
            return Ollama(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
                temperature=0
            )
        else:
            raise ValueError(f"Unsupported LLM_PROVIDER: {self.provider}")
