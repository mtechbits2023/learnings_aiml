import logging
from ..services.conversation_service import start_conversation, continue_conversation

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

file_handler = logging.FileHandler(
    "self_care_app.log",
    encoding="utf-8"
)

file_handler.setLevel(logging.DEBUG)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[console_handler, file_handler]    
)

logger = logging.getLogger(__name__)

def run_self_care_app():
    user_text = input("How can I help you today? ")

    # start conversation
    final_state = start_conversation(user_text)

    # assistant response
    print("Assistant: ", final_state["assistant_response"])

    # continue while missing parameters are present
    while final_state["missing_parameters"] and not final_state["is_abandoned"]:
        user_reply = input("\nYou: ")

        # prepare for the next state using the previous state values
        final_state = continue_conversation(final_state, user_reply)

        # assistant response
        print("Assistant: ", final_state["assistant_response"])

# execute the graph
if __name__ == "__main__":
    run_self_care_app()