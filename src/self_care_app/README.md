# Telecom Self-Care Application

## 1. Overview

A LangGraph-based conversational self-care application designed to understand telecom customer requests, identify service intents, extract relevant parameters, and collect missing information through contextual follow-up conversations.

The application uses a locally hosted LLM to interpret customer requests and maintains conversational state using LangGraph checkpointing with SQLite.

The current implementation focuses on intent understanding, parameter validation, conversational clarification, and persistent conversation management.

## 2. Key Features

- **Intent Classification:** Identifies customer intents using an LLM and a configurable intent catalogue.
- **Parameter Extraction:** Extracts relevant parameters from natural-language requests.
- **Parameter Validation:** Validates mandatory parameters against predefined business requirements.
- **Contextual Clarification:** Asks follow-up questions when mandatory information is missing.
- **Follow-up Interpretation:** Interprets customer responses in the context of the original request.
- **Structured LLM Output:** Uses Pydantic models to structure and validate LLM responses.
- **Conversation Management:** Supports multiple conversations using unique thread IDs.
- **Persistent Checkpointing:** Uses SQLite-based LangGraph checkpointing to preserve conversation state across application restarts.
- **Local LLM Execution:** Uses Ollama to run Llama 3.1 8B locally.

## 3. Architecture

The application follows a modular architecture with separate responsibilities for conversation management, intent processing, graph orchestration, and the command-line interface.

### High-Level Components

1. **CLI Layer**
   - Accepts customer requests.
   - Starts new conversations.
   - Supports resuming previously saved conversations.

2. **Conversation Service Layer**
   - Initializes conversation state.
   - Manages conversation thread IDs.
   - Invokes and continues LangGraph workflows.

3. **Core Processing Layer**
   - Intent classification.
   - Parameter extraction and validation.
   - Follow-up interpretation.
   - Conditional workflow routing.

4. **Persistence Layer**
   - SQLite database.
   - LangGraph SqliteSaver.
   - Persistent conversation checkpoints.

## 4. LangGraph Workflow

The graph manages the conversational lifecycle through the following nodes:

- **Interpret Request:** Identifies the intent and extracts parameters for a new request, or interprets a follow-up response.
- **Validate Parameters:** Checks whether all mandatory parameters are available.
- **Clarification:** Requests missing information from the customer.
- **Complete:** Marks the request as ready for the execution layer.
- **Abandoned:** Handles cases where the required information remains unavailable or unclear.

Conditional routing determines whether the workflow should ask for clarification, complete parameter collection, or terminate the request.

## 5. Supported Telecom Intents

The current intent catalogue includes:

| Intent | Description |
|---|---|
| balance_enquiry | Check customer account balance |
| call_detail_retrieval | Retrieve call history or call details |
| roaming_eligibility | Check roaming availability |
| roaming_activation | Request roaming activation |
| raise_service_ticket | Report a service issue |
| unsupported_request | Handle requests outside the supported scope |

The intent catalogue also defines mandatory and optional parameters for each supported intent.

## 6. Conversation State and Persistence

The application uses LangGraph state management to maintain:

- Original customer request.
- Current user input.
- User and assistant conversation histories.
- Classified intent and extracted parameters.
- Missing parameters.
- Pending clarification parameter.
- Parameter status.
- Assistant response.

SQLite-based checkpointing is implemented using LangGraph's `SqliteSaver`.

Each conversation is associated with a unique thread ID, allowing the application to retrieve previously persisted graph state and resume a conversation.

The checkpoint database is stored locally under the project's `checkpoints` directory.

## 7. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| LangChain | LLM integration |
| LangGraph | Workflow orchestration and state management |
| Ollama | Local LLM runtime |
| Llama 3.1 8B | Intent classification and follow-up interpretation |
| Pydantic | Structured output validation |
| SQLite | Persistent checkpoint storage |
| SqliteSaver | LangGraph checkpoint persistence |

## 8. Project Structure

```text
self_care_app/
│
├── cli/
│   ├── main.py
│   └── main_persistent.py
│
├── core/
│   ├── graph.py
│   ├── intent_catalog.py
│   └── intent_classify.py
│
├── services/
│   └── conversation_service.py
│
├── test_checkpoint.py
├── test_checkpoint_mutithread.py
└── README.md
```

## 9. Prerequisites

- Python 3.11 or compatible version.
- Ollama installed and running.
- Llama 3.1 8B model available locally.
- Required Python packages for LangChain, LangGraph, Ollama integration, Pydantic and SQLite checkpointing.

Download the model using:

```bash
ollama pull llama3.1:8b
```

Ensure the dependencies are installed before running the application.

## 10. Running the Application

From the `src` directory, execute the CLI application as a Python module:

```bash
python -m self_care_app.cli.main
```

For the persistent CLI:

```bash
python -m self_care_app.cli.main_persistent
```

The persistent CLI provides options to start a new conversation or resume an existing conversation using its previously generated thread ID.

## 11. Checkpoint Testing

The project includes checkpoint testing examples covering:

- Saving and retrieving conversation state.
- Continuing conversations using existing thread IDs.
- Maintaining separate states for multiple conversation threads.

The test scripts can be executed from the `src` directory:

```bash
python -m self_care_app.test_checkpoint
python -m self_care_app.test_checkpoint_mutithread
```

## 12. Current Scope and Future Enhancements

The current implementation establishes the conversational foundation for a telecom self-care system.

Potential future enhancements include:

- Integration with telecom backend APIs and service tools.
- Execution of validated customer service requests.
- Customer authentication and authorization.
- Human approval for sensitive service operations.
- Additional intents and domain-specific workflows.
- Production-grade persistence and concurrent request handling.
- Observability, performance monitoring and evaluation.

---

**Project Status:** Working prototype focused on conversational intent understanding, parameter collection, and persistent LangGraph state management.