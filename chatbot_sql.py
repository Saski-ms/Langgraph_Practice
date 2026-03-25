import streamlit as st
from langchain_core.messages import HumanMessage, AIMessageChunk
from chatbot_sql_backed import chatbot,retrive_all_threads
import uuid

def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id=generate_thread_id()
    st.session_state['thread_id']=thread_id
    st.session_state['message_history']=[]
    add_thread_id(thread_id) 

def add_thread_id(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

# def fetch_thread_conv(thread_id):
#     state=chatbot.get_state(config=config)
#     return state.values.get('messages',[])

def fetch_thread_conv(thread_id):
    config = {'configurable': {'thread_id': thread_id}}
    state = chatbot.get_state(config=config)
    return state.values.get('messages', [])

# Initialize session state
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = str(generate_thread_id()) 

if 'chat_threads' not in st.session_state:#reload the window
    st.session_state['chat_threads'] = retrive_all_threads()

add_thread_id(st.session_state['thread_id'])

 
#Streamlit UI
st.sidebar.title("Langgraph chatbot")
if st.sidebar.button("New Chat"):
    reset_chat()
st.sidebar.title("My Coversations")

for thread_id in st.session_state['chat_threads'][::-1]:#reverse the chat conv
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id']=thread_id
        messages=fetch_thread_conv(thread_id)

        temp_msg=[]

        for msg in messages:
            if isinstance(msg,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_msg.append({'role':role,'content':msg.content})

        st.session_state['message_history']=temp_msg

    


config = {'configurable': {'thread_id': st.session_state['thread_id']}}


# Display previous messages
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Start Typing')
thread_id = st.session_state['thread_id']


if user_input:
    # Store user message
    st.session_state['message_history'].append({
        'role': 'user',
        'content': user_input
    })

    with st.chat_message('user'):
        st.write(user_input)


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


