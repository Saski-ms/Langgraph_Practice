import streamlit as st
import uuid
from langchain_core.messages import HumanMessage, AIMessage
from graph import chatbot_graph


# --- Setup Page ---
st.set_page_config(page_title="Hybrid Categorizing Chatbot", layout="centered")
st.title("🤖 Intelligent Chatbot (Math & Text)")
st.markdown("This chatbot uses **LangGraph** to classify your query and route it to either a specialized Math engine or a general Text responder.")

# --- Initialization ---
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = str(uuid.uuid4())

# --- Sidebar Controls ---
with st.sidebar:
    st.header("Controls")
    if st.button("New Chat", use_container_width=True):
        st.session_state["thread_id"] = str(uuid.uuid4())
        st.rerun()
    st.caption(f"Current Thread ID:")
    st.code(st.session_state["thread_id"], language=None)

# --- Conversation History ---
config = {"configurable": {"thread_id": st.session_state["thread_id"]}}

# Retrieve state from LangGraph's Sqlite checkpointer
try:
    state = chatbot_graph.get_state(config)
except Exception as e:
    st.error(f"Error accessing checkpoint database: {e}")
    state = None

messages = []
if state and hasattr(state, "values") and state.values:
    messages = state.values.get("messages", [])

# Render existing conversation
for msg in messages:
    if isinstance(msg, HumanMessage):
        st.chat_message("user").write(msg.content)
    elif isinstance(msg, AIMessage):
        st.chat_message("assistant").write(msg.content)

# --- Chat Input & Processing ---
if user_input := st.chat_input("Ask a question... (e.g. 'What is 25 * 4?' or 'Tell me a story')"):
    # Display user's question immediately
    st.chat_message("user").write(user_input)

    # Process via LangGraph
    with st.chat_message("assistant"):
        with st.spinner("Processing & Routing..."):
            input_message = HumanMessage(content=user_input)
            
            try:
                response = chatbot_graph.invoke(
                    {"messages": [input_message]},
                    config=config
                )
                # The latest message is the AI response
                ai_msg = response["messages"][-1]
                st.write(ai_msg.content)
            except Exception as e:
                st.error(f"An error occurred during graph execution: {e}")
