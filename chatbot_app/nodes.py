from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langsmith import traceable

from state import ChatState

load_dotenv()

# Using specialized LLMs setup for Math vs Text
math_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
text_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

@traceable(name="math_node",run_type="tool")
def math_node(state: ChatState) -> ChatState:
    """
    Node dedicated to processing mathematical queries.
    """
    messages = state["messages"]
    system_msg = SystemMessage(
        content="You are a dedicated Math AI Assistant. Answer mathematical queries accurately. "
                "Evaluate expressions safely and show steps if the problem is complex. "
                "Keep your focus strictly on the numerical and logical evaluation."
    )
    # Combine the system prompt with the conversation history
    response = math_llm.invoke([system_msg] + messages)
    return {"messages": [response]}

@traceable(name="text_node",run_type="tool")
def text_node(state: ChatState) -> ChatState:
    """
    Node dedicated to processing general textual queries.
    """
    messages = state["messages"]
    system_msg = SystemMessage(
        content="You are a helpful general-purpose AI assistant. Answer the user's queries conversationally. "
                "If asked about math, gently remind them that you are the 'Text Node', but still try your best."
    )
    # Combine the system prompt with the conversation history
    response = text_llm.invoke([system_msg] + messages)
    return {"messages": [response]}
