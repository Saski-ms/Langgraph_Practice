from langgraph.graph import StateGraph,START,END
from langchain_openai import ChatOpenAI
from typing import TypedDict,Annotated
from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage
from langgraph.checkpoint.memory import MemorySaver#for data persistence for example project ,fir huge data we have redis,mongo etc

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

checkpointer=MemorySaver()
graph=StateGraph(ChatState)

graph.add_node('chat_node',chat_node)


graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot=graph.compile(checkpointer=checkpointer)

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