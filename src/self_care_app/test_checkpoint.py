from .core.graph import SelfCareState, graph
from pprint import pprint

def test_checkpointing():
    config = {
        "configurable" : {
            "thread_id":"conversation_101"
        }
    }

# -----------------------------------
    # Invocation 1: Initial user request
    # -----------------------------------

    user_text = "I want to activate international roaming service"

    initial_state: SelfCareState = {
        "original_request": user_text,
        "current_user_input": user_text,
        "user_history": [user_text],
        "assistant_history": [],
        "llm_response": None,
        "missing_parameters": [],
        "pending_parameter": None,
        "parameter_status": {},
        "assistant_response": "",
        "is_abandoned": False
    }

    print("\n--- First invocation ---")

    checkpoint = graph.get_state(config)
    print("\n--- Checkpoint snapshot before 1st invocation ---")
    pprint(checkpoint.values)

    result1 = graph.invoke(initial_state, config=config)

    print("Assistant:", result1["assistant_response"])
    print("User history:", result1["user_history"])
    print("Missing parameters:", result1["missing_parameters"])

    print("\n complete state after 1st invocation")
    pprint(result1)

    checkpoint = graph.get_state(config)
    print("\n--- Checkpoint snapshot after 1st invocation ---")
    pprint(checkpoint.values)

    # -----------------------------------
    # Invocation 2: Follow-up user message
    # -----------------------------------

    user_reply = "I want to go to Rome"

    # Notice: We are NOT passing the complete previous state.
    # LangGraph should restore it using thread_id.

    follow_up_input = {
        "current_user_input": user_reply,
        "user_history": result1["user_history"] + [user_reply]
    }

    print("\n--- Second invocation ---")

    checkpoint = graph.get_state(config)
    print("\n--- Checkpoint snapshot before 2nd invocation ---")
    pprint(checkpoint.values)

    result2 = graph.invoke(follow_up_input, config=config)

    checkpoint = graph.get_state(config)
    print("\n--- Checkpoint snapshot after 2nd invocation ---")
    pprint(checkpoint.values)

    print("Assistant:", result2["assistant_response"])
    print("User history:", result2["user_history"])
    print("Missing parameters:", result2["missing_parameters"])

    print("\n complete state after 2nd invocation")
    pprint(result2)

    pprint(checkpoint.config)
    pprint(checkpoint.metadata)

if __name__ == "__main__":
    test_checkpointing()

