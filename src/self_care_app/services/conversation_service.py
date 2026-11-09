import logging
from ..core.graph import SelfCareState, graph

logger = logging.getLogger(__name__)

def start_conversation(user_text: str) -> SelfCareState:

    # initialize state for the initial request
    state: SelfCareState = {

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
    
    #print("\nInitial state before invocation: ")
    #print(state)
    logger.debug("Initial state before graph invocation: %s", state)
    logger.info("Before initial Graph invocation")

    # invoke the graph flow
    final_state = graph.invoke(state)

    logger.debug("Initial state after graph invocation: %s", final_state)
    logger.info("Graph invocation completed successfully")
    return final_state

def continue_conversation(final_state: SelfCareState, user_reply: str)  -> SelfCareState:
        
    # prepare for the next state using the previous state values
    next_state: SelfCareState = {
        **final_state,
        "current_user_input":user_reply,
        "user_history":final_state["user_history"] + [user_reply],
    }

    # logging the Intermediary state
    logger.debug("Intermediary state before graph invocation: %s", next_state)
    logger.info("Before Intermediary Graph invocation")

    # invoke the graph flow
    final_state = graph.invoke(next_state)

    # logging the Intermediary state
    logger.debug("Intermediary state after graph invocation: %s", final_state)
    logger.info("Intermediary Graph invocation successful")

    #return the state
    return final_state
