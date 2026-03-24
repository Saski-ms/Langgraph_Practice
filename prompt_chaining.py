from langgraph.graph import StateGraph,START,END
from langchain_openai import ChatOpenAI
from typing import TypedDict
from dotenv import load_dotenv

load_dotenv()


model=ChatOpenAI()

class Blogstate(TypedDict):
    title:str
    outline:str
    content:str


def create_outline(state:Blogstate)->Blogstate:
    title=state['title']
    prompt=f"Generate outline on topic {title}"
    outline=model.invoke(prompt).content
    state['outline']=outline

    return state

def create_blog(state:Blogstate)->Blogstate:
    title=state['title']
    outline=state['outline']
    prompt=f"Write a detailed blog on title {title} using outline {outline}"
    blog=model.invoke(prompt).content
    state['content']=blog

    return state

graph=StateGraph(Blogstate)

graph.add_node('create_outline',create_outline)
graph.add_node('create_blog',create_blog)




graph.add_edge(START,'create_outline')
graph.add_edge('create_outline','create_blog')

graph.add_edge('create_blog',END)


workflow=graph.compile()

res=workflow.invoke({'title':'AI'})
print(res['content'])