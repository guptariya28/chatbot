model = os.getenv("AZURE_OPENAI_DEPLOYMENT")

llm = ChatOpenAI(
    model=model,
    base_url=os.getenv("AZURE_OPENAI_ENDPOINT").rstrip("/") + "/openai/deployments/" + model,
    api_key=os.getenv("AZURE_OPENAI_KEY"),
    use_responses_api=True,
    reasoning={"effort": "low"},
    store=False,
    include=["reasoning.encrypted_content"],
    max_retries=5,
)

def get_text(message):
    if isinstance(message.content, str):
        return message.content
    return "".join(part.get("text", "") for part in message.content
                   if isinstance(part, dict) and part.get("type") == "text")

"answer": get_text(state["messages"][-1]),
