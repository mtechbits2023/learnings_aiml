from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from self_care_intent_classify import classify_intent, IntentResult

# define the state that flows through the graph
class SelfCareState(TypedDict):
    user_input: str
    llm_response: IntentResult | None

def classify_intent_node(state:SelfCareState) -> dict:
    response = classify_intent(state["user_input"])
    return {"llm_response": response}


# build the langgraph work flow
builder = StateGraph(SelfCareState)

builder.add_node("classify_intent", classify_intent_node)

builder.add_edge(START, "classify_intent")
builder.add_edge("classify_intent", END)

graph = builder.compile()

# execute the graph
if __name__ == "__main__":
    user_text = input("Enter your self care request: ")

    state: SelfCareState = {
        "user_input": user_text,
        "llm_response": None
        }

    print("\n State before graph.invoke():")
    print(state)

    final_state = graph.invoke(state)

    print("\n State after graph.invoke():")
    print(final_state)

    intent_result = final_state["llm_response"]
    #print("\nType of llm_response:")
    #print(type(intent_result))

    if intent_result is not None:
        print("\nIntent:")
        print(intent_result.intent)

        print("\nParameters:")
        print(intent_result.parameters)

        #print("\nPydantic object as a dictionary:")
        #print(intent_result.model_dump())        
        

