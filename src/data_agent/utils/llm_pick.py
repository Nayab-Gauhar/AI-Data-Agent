import os
import warnings
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

warnings.filterwarnings("ignore")
load_dotenv()

BASE_URL = "http://localhost:20128/v1"
API_KEY = os.getenv("CUSTOM_API_KEY")


def pick_llm(Level: str) -> ChatOpenAI:
    """
    Picks the appropriate LLM based on the level of the question.

    Args:
        Level (str): The level of the question, can be "low", "medium", or "high".

    Returns:
        ChatOpenAI: The LLM instance configured for your local endpoint.
    """
    level = Level.lower()

    if level == "high":
        model_name = "kr/claude-opus-5.5"
    elif level == "medium":
        model_name = "kr/claude-sonnet-5.5"
    elif level == "low":
        model_name = "kr/claude-haiku-5.5"
    else:
        raise ValueError(f"Unsupported level: {Level}")

    return ChatOpenAI(
        base_url=BASE_URL,
        api_key=API_KEY,
        model=model_name,
        temperature=0.7,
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
