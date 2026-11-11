from .core.graph import SelfCareState, graph
from pprint import pprint

def test_checkpointing():
    config1 = {
        "configurable" : {
            "thread_id":"conversation_101"
        }
    }

    config2 = {
        "configurable" : {
            "thread_id":"conversation_102"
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

    #print("\n--- First invocation ---")

    ##checkpoint = graph.get_state(config)
    #print("\n--- Checkpoint snapshot before 1st invocation ---")
    #pprint(checkpoint.values)

    result1 = graph.invoke(initial_state, config=config1)
    result2 = graph.invoke(initial_state, config=config2)

    #print("Assistant:", result1["assistant_response"])
    #print("User history:", result1["user_history"])
    #print("Missing parameters:", result1["missing_parameters"])

    #print("\n complete state after 1st invocation")
    #pprint(result1)

    ##print("\n complete state after 1st invocation")
    #pprint(result1)

    checkpoint1 = graph.get_state(config1)
    print("\n--- Checkpoint1 snapshot after 1st invocation ---")
    pprint(checkpoint1.values)

    checkpoint2 = graph.get_state(config2)
    print("\n--- Checkpoint2 snapshot after 1st invocation ---")
    pprint(checkpoint2.values)

    # -----------------------------------
    # Invocation 2: Follow-up user message
    # -----------------------------------

    user_reply1 = "I want to go to Rome"
    user_reply2 = "I want to go to Japan"

    # Notice: We are NOT passing the complete previous state.
    # LangGraph should restore it using thread_id.

    follow_up_input1 = {
        "current_user_input": user_reply1,
        "user_history": result1["user_history"] + [user_reply1]
    }

    follow_up_input2 = {
        "current_user_input": user_reply2,
        "user_history": result1["user_history"] + [user_reply2]
    }

    print("\n--- Second invocation ---")

    #checkpoint = graph.get_state(config)
    #print("\n--- Checkpoint snapshot before 2nd invocation ---")
    #pprint(checkpoint.values)

    result3 = graph.invoke(follow_up_input1, config=config1)
    result4 = graph.invoke(follow_up_input2, config=config2)    

    #checkpoint = graph.get_state(config)
    #print("\n--- Checkpoint snapshot after 2nd invocation ---")
    #pprint(checkpoint.values)

    ##print("Assistant:", result2["assistant_response"])
    #print("User history:", result2["user_history"])
    #print("Missing parameters:", result2["missing_parameters"])

    print("\n complete state of 1st thread after 2nd invocation")
    pprint(result3)

    print("\n complete state of 2nd thread after 2nd invocation")
    pprint(result4)


    #pprint(checkpoint.config)
    #pprint(checkpoint.metadata)

if __name__ == "__main__":
    test_checkpointing()

