import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings

load_dotenv()
key = os.getenv("AZURE_OPENAI_KEY")
endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

try:
    emb = AzureOpenAIEmbeddings(azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING"),
                                openai_api_key=key, azure_endpoint=endpoint, api_version="2024-10-21")
    emb.embed_query("hello")
    print("EMBEDDING: works")
except Exception as e:
    print("EMBEDDING: failed ->", str(e)[:150])

try:
    llm = AzureChatOpenAI(azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
                          openai_api_key=key, azure_endpoint=endpoint, api_version="2024-10-21")
    print("CHAT:", llm.invoke("Say hello in one word").content)
except Exception as e:
    print("CHAT: failed ->", str(e)[:150])
