
# import os
# from dotenv import load_dotenv
# from crewai import LLM

# load_dotenv()

# MODEL = os.getenv("OLLAMA_MODEL", "qwen3:1.7b")

# BASE_URL = os.getenv(
#     "OLLAMA_BASE_URL",
#     "http://localhost:11434/v1"
# )

# # Connect CrewAI to local Ollama
# llm = LLM(
#     model=MODEL,
#     custom_openai=True,
#     base_url=BASE_URL,
#     api_key="ollama",
#     temperature=0.1,
#     max_tokens=4096
# )

# print("LLM Configuration Successful")
# print("Model:", MODEL)
# print("URL:", BASE_URL)
import os
from dotenv import load_dotenv
from crewai import LLM
from crewai_tools import TavilySearchTool

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "qwen3:1.7b")

BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434/v1"
)

# Ollama LLM
llm = LLM(
    model=MODEL,
    custom_openai=True,
    base_url=BASE_URL,
    api_key="ollama",
    temperature=0.1,
    max_tokens=4096
)

# Tavily Search Tool
tavily_tool = TavilySearchTool()

print("LLM Configuration Successful")
print("Model:", MODEL)
print("URL:", BASE_URL)
print("Tavily Search Tool Initialized")