import streamlit as st
from langchain_core.messages import HumanMessage, AIMessageChunk
from basic_chatbot import chatbot

# Initialize session state
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

# Display previous messages
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Start Typing')
thread_id = '1'

if user_input:
    # Store user message
    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    with st.chat_message('user'):
        st.write(user_input)

    config = {'configurable': {'thread_id': thread_id}}

    with st.chat_message('assistant'):

        def stream_generator():
            for msg, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=config,
                stream_mode='messages'
            ):
                if isinstance(msg, AIMessageChunk) and msg.content:
                    yield msg.content

        ai_message = st.write_stream(stream_generator())

    # Store assistant response
    st.session_state['message_history'].append({
        'role': 'assistant',
        'content': ai_message
    })



