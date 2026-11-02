from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from self_care_intent_classify import (
    classify_intent, 
    IntentResult, 
    validate_required_parameter,
)

# define the state that flows through the graph
class SelfCareState(TypedDict):
    user_input: str
    llm_response: IntentResult | None
    missing_parameters: list[str]
    assistant_response: str

def classify_intent_node(state:SelfCareState) -> dict:
    response = classify_intent(state["user_input"])
    return {"llm_response": response}

def validate_parameters_node(state:SelfCareState) -> dict:
    intent_result = state["llm_response"]

    if intent_result is None:
        raise ValueError("Intent classification result is missing")
    
    missing = validate_required_parameter(intent_result)
    return {
        "missing_parameters": missing
    }

def route_after_validation(state:SelfCareState) -> str:
    if state["missing_parameters"]:
        return "clarification"

    return "complete"

def clarification_node(state:SelfCareState) -> dict:
    missing_parameters = state["missing_parameters"]
    if "destination" in missing_parameters:
        message = (
            "Which country or region would you like to use "
            "international roaming in?"
        )
    else:
        message = (
            "Please provide the following required parameter"
            f"{', '.join(missing_parameters)}."
        )
    return {"assistant_response": message}

def parameter_complete_node(state:SelfCareState) -> dict:
    return {
        "assistant_response": (
            "All required parameters are available "
            "The request is ready for the execution layer."
        )
    }

# build the langgraph work flow
builder = StateGraph(SelfCareState)

builder.add_node("classify_intent", classify_intent_node)
builder.add_node("validate_parameters", validate_parameters_node)
builder.add_node("clarification", clarification_node)
builder.add_node("complete", parameter_complete_node)

builder.add_edge(START, "classify_intent")
builder.add_edge("classify_intent", "validate_parameters")
builder.add_conditional_edges (
    "validate_parameters",
    route_after_validation, {
        "clarification", "clarification",
        "complete", "complete",
    },
)
builder.add_edge("clarification", END)
builder.add_edge("complete", END)

#builder.add_edge("validate_parameters", END)
graph = builder.compile()

# execute the graph
if __name__ == "__main__":
    user_text = input("Enter your self care request: ")

    state: SelfCareState = {
        "user_input": user_text,
        "llm_response": None,
        "missing_parameters": [],
        "assistant_response": "",
        }

    print("\n State before graph.invoke():")
    print(state)

    final_state = graph.invoke(state)

    print("\n State after graph.invoke():")
    print(final_state)

    '''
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
    ''' 

