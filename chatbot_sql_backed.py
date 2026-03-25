from langgraph.graph import StateGraph,START,END
from langchain_openai import ChatOpenAI
from typing import TypedDict,Annotated
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from langgraph.checkpoint.sqlite import SqliteSaver #for data persistence for example project ,fir huge data we have redis,sql etc
import sqlite3

load_dotenv()


model=ChatOpenAI(streaming=True)

class ChatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]

def chat_node(state:ChatState)->ChatState:
    messages=state['messages']
    response=model.invoke(messages)

    return {
        "messages": [response]
    }

conn=sqlite3.connect(database="Chatbot.db",check_same_thread=False)

checkpointer=SqliteSaver(conn=conn)
graph=StateGraph(ChatState)

graph.add_node('chat_node',chat_node)


graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot=graph.compile(checkpointer=checkpointer)

def retrive_all_threads():
    all_thread=set()
    for checkpoint in checkpointer.list(None):#we need all the thread conversations
        all_thread.add(checkpoint.config['configurable']['thread_id'])
    return list(all_thread)
# res=chatbot.invoke({'messages': [HumanMessage(content='What is the capital of India?')]},config=config)
# print(res)

thread_id='1'

if __name__ == "__main__":
    thread_id = '1'
    config = {"configurable": {"thread_id": thread_id}}

    while True:
        user_message = input("Enter User msg: ")

        if user_message.strip().lower() in ['exit', 'bye']:
            break

        resp = chatbot.invoke(
            {'messages': [HumanMessage(content=user_message)]},
            config=config
        )

        print("AI:", resp['messages'][-1].content)