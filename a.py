import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_openai import AzureOpenAIEmbeddings

load_dotenv()

embeddings = AzureOpenAIEmbeddings(
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING"),
    openai_api_key=os.getenv("AZURE_OPENAI_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-10-21",
)

folders = ["vectorstore_SAP", "vectorstore_support_IT", "vectorstore_asset",
           "vectorstore_sac_fun", "vectorstore_sac_tech",
           "vectorstore_know_func", "vectorstore_know_process"]

for name in folders:
    if not os.path.isdir(name):
        print(name, "-> folder not found")
        continue
    store = FAISS.load_local(name, embeddings, allow_dangerous_deserialization=True)
    docs = list(store.docstore._dict.values())
    print("\n", name, "->", len(docs), "chunks")
    for doc in docs[:3]:
        print("   ", doc.metadata)
