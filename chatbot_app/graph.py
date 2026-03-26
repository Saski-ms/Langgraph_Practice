import sqlite3
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import ChatState
from classifier import classify_query
from nodes import math_node, text_node
from langsmith import traceable
from dotenv import load_dotenv


load_dotenv()

@traceable(name="route_query",run_type="tool")
def route_query(state: ChatState) -> str:
    """
    Inspect the most recent message and decide whether to route to 'math' or 'text'.
    """
    messages = state["messages"]
    last_message = messages[-1].content
    decision = classify_query(last_message)
    return decision

# 1. Initialize StateGraph
graph_builder = StateGraph(ChatState)

# 2. Add Nodes
graph_builder.add_node("math", math_node)
graph_builder.add_node("text", text_node)

# 3. Add Edges & Conditional Routing
graph_builder.add_conditional_edges(
    START,
    route_query,
    {
        "math": "math",
        "text": "text"
    }
)

graph_builder.add_edge("math", END)
graph_builder.add_edge("text", END)

# 4. Setup Checkpointer (SQLite memory persistence)
# We make check_same_thread=False since Streamlit's runtime can span multiple threads.
# We connect to database.
conn = sqlite3.connect("chat_history.db", check_same_thread=False)
memory = SqliteSaver(conn)

# 5. Compile the app
chatbot_graph = graph_builder.compile(checkpointer=memory)
