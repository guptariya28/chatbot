import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.tools import tool

load_dotenv(override=True)

@tool
def search_documents(question: str) -> str:
    """Search the documents. Call this for every question."""
    return ""

llm = AzureChatOpenAI(
    azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    openai_api_key=os.getenv("AZURE_OPENAI_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2025-04-01-preview",
    use_responses_api=True,
    reasoning={"effort": "low"},
)

reply = llm.bind_tools([search_documents]).invoke("How to change Project Name?")
print("TOOL CALLS:", reply.tool_calls)
