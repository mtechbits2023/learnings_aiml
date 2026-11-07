from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from intent_catalog import INTENT_CATALOG

from self_care_intent_classify import (
    classify_intent,
    interpret_follow_up,
    IntentResult, 
    validate_required_parameter,
    FollowUpResult,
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
    parameter_status: dict[str, str]

    assistant_response: str
    is_abandoned: bool

def initialize_parameter_status(
        intent_result: IntentResult
    ) -> dict[str, str]:

    intent_details = INTENT_CATALOG[intent_result.intent]
    parameter_status = {}

    for param_name, param_value in intent_details["parameters"].items():

        value = intent_result.parameters.get(param_name)

        if value is not None and value.strip().lower() not in {
            "",
            "unknown",
            "not specified",
            "none",
            "n/a"
        }:
            parameter_status[param_name] = "answered"

        elif param_value["required"]:
            parameter_status[param_name] = "pending"

    return parameter_status

def validate_follow_up_result(
        intent: str,
        response: FollowUpResult,
        current_pending_parameter: str,
) -> tuple[dict[str, str], dict[str, str], bool]:

    parameters = INTENT_CATALOG[intent]["parameters"]

    validated_param = {}
    validated_status = {}

    supported_statuses = {"answered", "not_sure", "irrelevant"}

    for param_key, status in response.parameter_status.items():

        # irrelevant parameter
        if param_key not in parameters:
            continue

        # irrelevant status
        if status not in supported_statuses:
            continue

        value = response.parameters.get(param_key)
        if status == "answered":
            if value is None or value.strip().lower() in {
                "",
                "none",
                "unknown",
                "not specified",
                "n/a"
            }:
                continue

            validated_param[param_key] = value
            validated_status[param_key] = "answered"
        #else:
        #    validated_status[param_key] = status

    return validated_param, validated_status, not (current_pending_parameter in validated_param)

def interpret_request_node(state:SelfCareState) -> dict:
    if not state["llm_response"]:

        response = classify_intent(
            state["current_user_input"]
        )

        parameter_status = initialize_parameter_status(response)

        return {
            "llm_response": response,
            "original_request": state["current_user_input"],
            "parameter_status": parameter_status
        }

    response = interpret_follow_up (
        original_request=state["original_request"],
        current_intent=state["llm_response"].intent,
        current_parameters=state["llm_response"].parameters,
        missing_parameters=state["missing_parameters"],
        clarification_question=state["assistant_response"],
        user_reply=state["current_user_input"],
    )

    print("Extracted parameters:")
    print(response.parameters)

    print("Extracted statuses:")
    print(response.parameter_status)
    
    '''
    print("\n========== FOLLOW-UP DEBUG ==========")

    print("Follow-up LLM response:")
    print(response)

    print("Extracted parameters:")
    print(response.parameters)

    print("Extracted statuses:")
    print(response.parameter_status)

    valid_parameters, valid_status = validate_follow_up_result(
        intent=state["llm_response"].intent,
        response=response,
    )

    print("Validated parameters:")
    print(valid_parameters)

    print("Validated statuses:")
    print(valid_status)

    print("=====================================")
    '''

    valid_parameters, valid_status, is_abandoned = validate_follow_up_result(
        intent=state["llm_response"].intent,
        response=response,
        current_pending_parameter=state["pending_parameter"],
    )

    # merge the follow up parameters with the state's parameter list
    updated_parameter = {
        **state["llm_response"].parameters,
        **valid_parameters
    }

    updated_status = {
        **state["parameter_status"],
        **valid_status
    }

    updated_result = IntentResult (
        intent=state["llm_response"].intent,
        parameters=updated_parameter,
    )

    return {
        "llm_response":updated_result,
        "parameter_status":updated_status,
        "is_abandoned":is_abandoned,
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
    if not state["missing_parameters"]:
        return "complete"

    if state["is_abandoned"]:
        return "abandoned"
    
    return "clarification"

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

def abandoned_node(state:SelfCareState) -> dict:
    message = (
            "I couldn't proceed with your request because some required information is missing or unclear "
            "Please initiate a new request when you have the necessary details.")
    
    return {
        "assistant_response": message,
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
builder.add_node("abandoned", abandoned_node)

builder.add_edge(START, "interpret_request")
builder.add_edge("interpret_request", "validate_parameters")

builder.add_conditional_edges (
    "validate_parameters",
    route_after_validation, {
        "clarification":"clarification",
        "complete":"complete",
        "abandoned":"abandoned"
    },
)
builder.add_edge("clarification", END)
builder.add_edge("complete", END)
builder.add_edge("abandoned", END)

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
        "parameter_status":dict[str, str],
        "parameter_status": {},
        "assistant_response": "",
        "is_abandoned": False
    }

    print("\nInitial state before invocation: ")
    print(state)

    # invoke the graph flow
    final_state = graph.invoke(state)

    print("\nInitial state after invocation: ")
    print(final_state)

    # assistant response
    print("\nAssistant:", final_state["assistant_response"])

    # continue while missing parameters are present
    while final_state["missing_parameters"] and not final_state["is_abandoned"]:
        user_reply = input("\nYou: ")

        # prepare for the next state using the previous state values
        next_state: SelfCareState = {
            **final_state,
            "current_user_input":user_reply,
            "user_history":final_state["user_history"] + [user_reply],
        }

        print("\nState before invocation inside: ")
        print(next_state)

        # invoke the graph flow
        final_state = graph.invoke(next_state)

        print("\nState after invocation inside: ")
        print(final_state)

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

