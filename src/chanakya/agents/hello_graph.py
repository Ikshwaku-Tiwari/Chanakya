import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from chanakya.core.llm import get_llm


class AgentState(TypedDict):
    input: str
    output: str
    
def call_model_node(state: AgentState):
    user_input = state["input"]
    print(f"   [Node: call_model] Processing input: '{user_input}'")
    llm = get_llm(temperature=0.7) 
    response = llm.invoke(user_input)
    return {"output": response.content}

def build_hello_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("chatbot", call_model_node)
    workflow.set_entry_point("chatbot")
    workflow.add_edge("chatbot", END)
    app = workflow.compile()
    return app

if __name__ == "__main__":
    print("🚀 Testing LangGraph Setup...")
    
    bot = build_hello_graph()
    inputs = {"input": "Hello Chanakya! Explain what a 'State Graph' is in one sentence."}
    print("--- STARTING RUN ---")
    result = bot.invoke(inputs)
    
    print("--- RUN COMPLETE ---")
    print(f"🤖 Agent Reply: {result['output']}")