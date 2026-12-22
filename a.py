import os
import re
import warnings
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_community.vectorstores import FAISS
from langchain_openai import AzureOpenAIEmbeddings

load_dotenv()
warnings.filterwarnings("ignore", message="Relevance scores must be between 0 and 1")

# The folder where this file lives (the vectorstore_* folders sit next to it)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# If a FAQ match scores above this, we answer straight from the FAQ
FAQ_THRESHOLD = 0.45


# ---------------------------------------------------------------
# 1. The categories
#    Each category lists the vector store folder(s) it may search.
#    SAC and Knowledge Base have a second level called "modes".
#    A question only searches the folders of the category the user
#    clicked, so answers never mix between categories.
# ---------------------------------------------------------------
CATEGORIES = {
    "sap": {
        "title": "S/4 HANA – FIORI",
        "description": "Project management, billing adjustments, PO cockpit and other Fiori apps.",
        "stores": ["vectorstore_SAP"],
        "suggestions": "suggestions_SAP.json",
    },
    "it": {
        "title": "IT Support",
        "description": "Laptop, access, network, software and everyday IT help.",
        "stores": ["vectorstore_support_IT"],
        "suggestions": "suggestions_it.json",
    },
    "asset": {
        "title": "Asset Management",
        "description": "Asset requests, allocation, returns and lifecycle questions.",
        "stores": ["vectorstore_asset"],
        "suggestions": "suggestions_asset.json",
    },
    "sac": {
        "title": "SAC Bot",
        "description": "SAP Analytics Cloud guidance, from functional use to technical setup.",
        "modes": {
            "functional": {"label": "Functional", "stores": ["vectorstore_sac_fun"]},
            "technical": {"label": "Technical", "stores": ["vectorstore_sac_tech"]},
        },
        "suggestions": None,
    },
    "knowledge": {
        "title": "Knowledge Base",
        "description": "Company knowledge, organised by functional topics and processes.",
        "modes": {
            "functional": {"label": "Functional", "stores": ["vectorstore_know_func"]},
            "process": {"label": "Process", "stores": ["vectorstore_know_process"]},
        },
        "suggestions": None,
    },
}


# ---------------------------------------------------------------
# 2. The embedding model (turns text into numbers for searching)
# ---------------------------------------------------------------
embeddings = AzureOpenAIEmbeddings(
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING"),
    openai_api_key=os.getenv("AZURE_OPENAI_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-10-21",
)

# Loaded vector stores are remembered here, so each folder is read only once
loaded_stores = {}


# ---------------------------------------------------------------
# 3. Small helper functions
# ---------------------------------------------------------------
def get_store_names(category, mode):
    # Return the list of folder names this category (and mode) may search
    info = CATEGORIES[category]

    if "modes" in info:
        return info["modes"][mode]["stores"]

    return info["stores"]


def load_store(name):
    # Load a FAISS folder the first time we need it, then reuse it
    if name in loaded_stores:
        return loaded_stores[name]

    path = os.path.join(BASE_DIR, name)

    if not os.path.isdir(path):
        print("Vector store folder not found:", path)
        loaded_stores[name] = None
        return None

    store = FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
    loaded_stores[name] = store
    return store


def get_score(item):
    # item looks like (document, score). Used to sort best match first
    return item[1]


def repeats_question(question_text, answer):
    # Some Excel rows have an "answer" that is just the question again.
    # We detect this by comparing the words used in both.
    question_words = set(re.findall(r"\w+", question_text.lower()))
    answer_words = set(re.findall(r"\w+", answer.lower()))

    if len(answer_words) == 0:
        return True

    same_words = answer_words & question_words
    share = len(same_words) / len(answer_words)
    return share >= 0.8


# ---------------------------------------------------------------
# 4. The search itself (app.py calls this)
# ---------------------------------------------------------------
@tool
def retrieve(question: str, category: str, mode: str = "") -> dict:
    """Search only the chosen category. Returns a FAQ answer (route 'faq') or document text for the LLM (route 'llm')."""

    # Step 1: search every folder of this category and collect the matches
    results = []
    for name in get_store_names(category, mode):
        store = load_store(name)
        if store is not None:
            matches = store.similarity_search_with_relevance_scores(question, k=10)
            results = results + matches

    # Step 2: keep the 10 best matches overall
    results = sorted(results, key=get_score, reverse=True)
    results = results[:10]

    # Step 3: is there a good FAQ match? Then answer directly.
    for doc, score in results:
        is_faq = doc.metadata.get("priority") == "faq"

        if is_faq and score > FAQ_THRESHOLD:
            answer = doc.page_content.split("Answer:")[-1].strip()
            faq_question = doc.metadata.get("question", "")

            if not repeats_question(faq_question, answer):
                return {"route": "faq", "answer": answer, "sources": [], "score": float(score)}

    # Step 4: no FAQ match, so give the documents to the LLM
    best_score = 0.0
    if len(results) > 0:
        best_score = float(results[0][1])

    context = ""
    sources = []
    for doc, score in results:
        context = context + doc.page_content + "\n\n"

        source = doc.metadata.get("source", "unknown")
        if source not in sources:
            sources.append(source)

    return {"route": "llm", "context": context, "sources": sources, "score": best_score}
