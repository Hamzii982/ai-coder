from langchain_openai import ChatOpenAI
from src.tools.tool_list import tool_list
from langchain_core.messages import trim_messages
from dotenv import load_dotenv

load_dotenv()

model = ChatOpenAI(model="gpt-4o-mini").bind_tools(tool_list)

def call_model(state):
    messages = state['messages']
    # Keep the system prompt and the last 10-20 messages
    trimmed_messages = trim_messages(
        messages,
        max_tokens=100000, # Leave room for the response
        strategy="last",
        token_counter=len, # Or use a proper tiktoken counter
        include_system=True # Don't lose your rules!
    )
    response = model.invoke(trimmed_messages)
    # We return a list to update the 'messages' in our state
    return {"messages": [response]}