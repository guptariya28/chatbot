from langchain_core.messages import HumanMessage, ToolMessage

question = HumanMessage("How to change Project Name?")
bot = llm.bind_tools([search_documents])
first = bot.invoke([question])
result = ToolMessage("Open the project and edit the Name field.", tool_call_id=first.tool_calls[0]["id"])
print(bot.invoke([question, first, result]).content)
