import os

def get_llm():
    """LangChain chat model if LLM_API_KEY is set; otherwise None (rule-based fallback is used)."""
    key = os.getenv("LLM_API_KEY")
    if not key: return None
    try:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.getenv("LLM_MODEL", "gpt-4o-mini"), api_key=key, temperature=0, timeout=30)
    except Exception:
        return None
