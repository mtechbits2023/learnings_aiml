import logging
import uuid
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

    # create a unique thread id
    thread_id = str(uuid.uuid4())

    # start conversation
    final_state = start_conversation(user_text, thread_id)

    # assistant response
    print("Assistant: ", final_state["assistant_response"])

    # continue while missing parameters are present
    while final_state["missing_parameters"] and not final_state["is_abandoned"]:
        user_reply = input("\nYou: ")

        # prepare for the next state using the previous state values
        final_state = continue_conversation(user_reply, thread_id)

        # assistant response
        print("Assistant: ", final_state["assistant_response"])

# execute the graph
if __name__ == "__main__":
    run_self_care_app()