import logging
import uuid
from ..services.conversation_service import start_conversation, continue_conversation
from ..core.graph import graph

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

def start_new_conversation():
    user_text = input("How can I help you today? ")

    # create a unique thread id
    thread_id = str(uuid.uuid4())

    # start conversation
    final_state = start_conversation(user_text, thread_id)

    # Display the conversation ID for future resumption
    print("\nConversation started.")
    print("Your thread ID:", thread_id)
    print("Please save this ID to resume the conversation later.")

    # assistant response
    print("Assistant: ", final_state["assistant_response"])
    return thread_id, final_state

def resume_conversation():

    # Display the conversation ID for future resumption
    thread_id = input("Enter the thread id you want to resume the application with: ").strip()

    # construct the config object for each thread
    config = {
        "configurable" : {
            "thread_id":thread_id
        }
    }

    snapshot = graph.get_state(config=config)
    if not snapshot.values:
        print("No saved conversation found for this thread id")
        return

    final_state = snapshot.values
    print("\nResuming conversation...")
    print("Previous assistant response:",
          final_state["assistant_response"])    

    # continue while missing parameters are present
    while final_state["missing_parameters"] and not final_state["is_abandoned"]:
        user_reply = input("\nYou: ")

        # prepare for the next state using the previous state values
        final_state = continue_conversation(user_reply, thread_id)

        # assistant response
        print("Assistant: ", final_state["assistant_response"])

    return final_state
    
def run_persistent_app():
    print("Self-Care Persistent application: ")
    print("1> Start a new conversation.")
    print("2> Resume a conversation.")
    print("3> Exit.")

    user_choice = input("\n Enter your choice: ").strip()

    if user_choice == "1":
        start_new_conversation()
    elif user_choice == "2":
        resume_conversation()
    elif user_choice == "3":
        print("Existing application.")
    else:
        print("Invalid choice")

# execute the graph
if __name__ == "__main__":
    run_persistent_app()