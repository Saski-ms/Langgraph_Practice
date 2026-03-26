import re
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from langsmith import traceable


load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

class RouteDecision(BaseModel):
    category: str = Field(description="Must be 'math' or 'text'.")


@traceable(name="classify_query",run_type="tool")
def classify_query(query: str) -> str:
    """
    Classify whether a user's query is math-related or general text.
    Uses a hybrid approach (Regex heuristic + LLM fallback).
    """
    # 1. Regex Heuristic: Check if the query is strictly a simple math expression
    # Allows numbers, spaces, and basic operators. e.g. "5 + 5", "10/2"
    math_pattern = r'^[\d\s\+\-\*\/\(\)\^\.\=]+$'
    # We also check if it starts with words like "calculate", "math", "integrate"
    math_keywords = ['calculate', 'math', 'compute', 'integrate', 'derive', 'multiply', 'divide', 'add', 'subtract', 'derivative', 'integral']
    
    if re.match(math_pattern, query.strip()):
        return "math"
    
    query_lower = query.lower()
    if any(query_lower.startswith(kw) for kw in math_keywords) and len(query.split()) < 5:
        return "math"
        
    # 2. LLM Fallback: Use standard structure generation
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an intelligent query classifier. Classify whether the user's query is asking for a mathematical calculation/operation ('math') or a general text-based response ('text'). Return ONLY a valid JSON with category='math' or 'text'."),
        ("human", "{query}")
    ])
    
    try:
        structured_llm = llm.with_structured_output(RouteDecision)
        chain = prompt | structured_llm
        decision: RouteDecision = chain.invoke({"query": query})
        
        # Guard against invalid hallucinations
        if decision.category.lower() == "math":
            return "math"
        else:
            return "text"
            
    except Exception as e:
        # Fallback entirely to text if parsing fails
        return "text"
