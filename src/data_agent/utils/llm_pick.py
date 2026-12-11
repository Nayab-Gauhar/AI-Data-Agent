import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

LLM_BASE_URL = os.environ["LLM_BASE_URL"]
LLM_API_KEY = os.environ["LLM_API_KEY"]

MODELS = {
    "low": os.environ["MODEL_LOW"],
    "medium": os.environ["MODEL_MEDIUM"],
    "high": os.environ["MODEL_HIGH"],
}

def pick_llm(level: str ,temperature: float = 0.0) -> ChatOpenAI:
    """
    Picks the appropriate LLM based on the level of the question.

    Args:
        level (str): The level of the question, can be "low", "medium", or "high".

    Returns:
        ChatOpenAI: The LLM instance configured for your local endpoint.
    """
    try:
        model = MODELS[level.lower()]
            
    except KeyError:
        raise ValueError(f"Unsupported level: {level}") from None

    return ChatOpenAI(
        base_url=LLM_BASE_URL,
        api_key=LLM_API_KEY,
        model=model,
        temperature=temperature,
        timeout=60,
        max_retries=2,
    )
# import time
# start = time.time()
# print(pick_llm("high").invoke("This is Nayab").content)
# print(time.time() - start)
# start = time.time()
# print(pick_llm("medium").invoke("This is Nayab").content)
# print(time.time() - start)
# start = time.time()
# print(pick_llm("low").invoke("This is Nayab").content)
# print(time.time() - start)
