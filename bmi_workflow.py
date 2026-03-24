from langgraph.graph import StateGraph,START,END
from typing import TypedDict

#defining state

class BMI(TypedDict):
    weight:float
    height:float
    bmi:float
    category:str

def calculate_bmi(state:BMI)->BMI:
    weight=state['weight']
    height=state['height']

    bmi=weight/(height**2)
    state['bmi']=round(bmi,2)

    return state

def label_bmi(state:BMI)->BMI:
    bmi=state['bmi']
    if bmi<18.5:
        state['category']="Underweight"
    elif 18.5<=bmi<=25:
        state['category']="Normal"
    else:
        state['category']="Overweight"

    return state


#define graph
bmi_graph=StateGraph(BMI)

#add nodes
bmi_graph.add_node('calculate_bmi',calculate_bmi)
bmi_graph.add_node('label_bmi',label_bmi)

#add edge
bmi_graph.add_edge(START,'calculate_bmi')
bmi_graph.add_edge('calculate_bmi','label_bmi')
bmi_graph.add_edge('label_bmi',END)

#compile graph
compile_bmi=bmi_graph.compile()


#execute the graph

output=compile_bmi.invoke({'weight':60,'height':1.54})

print(output)


