from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from self_care_intent_classify import (
    classify_intent,
    interpret_follow_up,
    IntentResult, 
    validate_required_parameter,
)

# define the state that flows through the graph
class SelfCareState(TypedDict):

    original_request: str
    current_user_input: str
    
    user_history: list[str]
    assistant_history: list[str]

    llm_response: IntentResult | None
    missing_parameters: list[str]
    pending_parameter: str | None

    assistant_response: str

def interpret_request_node(state:SelfCareState) -> dict:
    if not state["llm_response"]:

        response = classify_intent(
            state["current_user_input"]
        )

        return {
            "llm_response": response,
            "original_request": state["current_user_input"],
        }

    response = interpret_follow_up (
        original_request=state["original_request"],
        current_intent=state["llm_response"].intent,
        current_parameters=state["llm_response"].parameters,
        missing_parameters=state["missing_parameters"],
        clarification_question=state["assistant_response"],
        user_reply=state["current_user_input"],
    )

    return {
        "llm_response" : IntentResult (
            intent=state["llm_response"].intent,
            parameters= {
                **state["llm_response"].parameters,
                **response.parameters,
            },
        )
    }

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

        pending_parameter="destination"

    else:
        message = (
            "Please provide the following required parameter"
            f"{', '.join(missing_parameters)}."
        )

        pending_parameter=missing_parameters[0]

    return {
        "assistant_response": message,
        "pending_parameter":pending_parameter,
        "assistant_history": (
            state["assistant_history"] + [message]
        ),
    }

def parameter_complete_node(state:SelfCareState) -> dict:
    message = (
            "All required parameters are available "
            "The request is ready for the execution layer."
        )
    
    return {
        "assistant_response": message,
        "pending_parameter":None,
        "assistant_history": (
            state["assistant_history"] + [message]
        ),        
    }

def route_before_interpretation(state:SelfCareState) -> str:
    if state["pending_parameter"]:
        return "follow-up"
    
    return "new_request"

# build the langgraph work flow
builder = StateGraph(SelfCareState)

builder.add_node("interpret_request", interpret_request_node)
builder.add_node("validate_parameters", validate_parameters_node)
builder.add_node("clarification", clarification_node)
builder.add_node("complete", parameter_complete_node)

builder.add_edge(START, "interpret_request")
builder.add_edge("interpret_request", "validate_parameters")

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

def run_self_care_app():
    user_text = input("How can I help you today? ")

    # initialize state for the initial request
    state: SelfCareState = {

        "original_request": user_text,
        "current_user_input": user_text,
        "user_history": [user_text],
        "assistant_history": [],
        "llm_response": None,
        "missing_parameters": [],
        "pending_parameter": None,
        "assistant_response": ""
    }

    # invoke the graph flow
    final_state = graph.invoke(state)

    # assistant response
    print("\nAssistant:", final_state["assistant_response"])

    # continue while missing parameters are present
    while final_state["missing_parameters"]:
        user_reply = input("\nYou: ")

        # prepare for the next state using the previous state values
        next_state: SelfCareState = {
            **final_state,
            "current_user_input":user_reply,
            "user_history":final_state["user_history"] + [user_reply],
        }

        # invoke the graph flow
        final_state = graph.invoke(next_state)

        # assistant response
        print("\nAssistant:", final_state["assistant_response"])

# execute the graph
if __name__ == "__main__":
    run_self_care_app()

    '''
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

