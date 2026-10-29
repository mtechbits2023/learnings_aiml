from typing import Literal
from pydantic import BaseModel
from langchain_ollama import ChatOllama
from intent_catalog import INTENT_CATALOG


Supported_intents = tuple(INTENT_CATALOG.keys())
Intent_names = Literal[*Supported_intents]


# define the structured output schema
class IntentResult (BaseModel):
    intent: Intent_names
    parameters: dict[str, str]

'''
# define the structured output schema
class IntentResult (BaseModel):
    intent: Literal[
        "balance_inquiry",
        "call_detail_retrieval",
        "roaming_eligibility",
        "roaming_activation",
        "raise_service_ticket",
        "unsupported_request",        
    ]
    parameters: dict[str, str]
'''
    
# connect to our locally hosted model
llm = ChatOllama(
    model="llama3.1:8b",
    temperature = 0
)

structured_llm = llm.with_structured_output(IntentResult)

def format_intent_classify() -> str :
    catalog_lines = []

    for intent_name, details in INTENT_CATALOG.items():
        catalog_lines.append(f"Intent: {intent_name}")

        for detail_key, detail_value in details.items():

            if "description" in detail_key.lower():
                catalog_lines.append(
                    f"Description: {detail_value}"
                )
            
            elif "parameter" in detail_key.lower():
                catalog_lines.append("Relevant parameters:")

                if detail_value:
                    for param_key, param_value in detail_value.items():
                        catalog_lines.append(
                            f"   - {param_key}: {param_value}"
                        )
                else:
                    catalog_lines.append("   - None")

        catalog_lines.append("")

    return "\n".join(catalog_lines)

def classify_intent(user_input: str) -> IntentResult:

    catalog_text = format_intent_classify()

    prompt = f"""
You are the intent classifier for a telecom self-care application.

Your tasks are:
1. Identify the user's intent.
2. Extract relevant parameters.
3. Normalize parameter values when appropriate.

Use the following intent catalog:

{catalog_text}

Rules:
- Select exactly one intent from the catalog.
- Use only the canonical intent names listed in the catalog.
- Extract parameters that are explicitly stated or reasonably
  inferable from the user's request.
- Normalize values when appropriate. For example,
  "the last three months" can become "3 months".
- Do not invent customer-specific facts, account data,
  or information that cannot be inferred from the request.
- Do not include parameters that are irrelevant to the request.
- If a parameter is unavailable and cannot reasonably be
  inferred, omit it.
- Do not treat a parameter as mandatory merely because it appears
  in the catalog.
- If no parameters are relevant, return an empty object.

User request:
{user_input}
"""

    response = structured_llm.invoke(prompt)
    return response

'''
# 4. Define the intent-classification function
def classify_intent(user_input: str) -> IntentResult:
    prompt = f"""
You are the intent classifier for a telecom self-care application.

Your tasks are:
1. Identify the user's intent.
2. Extract relevant parameters.
3. Normalize parameter values when appropriate.

Choose exactly one intent from this catalog:

1. balance_inquiry
   Purpose: Check the customer's current balance.
   Relevant parameters: account_type, only if explicitly specified.

2. call_detail_retrieval
   Purpose: Retrieve call history or call details.
   Relevant parameters:
   - duration: requested time period
   - call_type: incoming, outgoing, or all calls, if applicable
   - date_range: specific start and end dates, if provided

3. roaming_eligibility
   Purpose: Check whether roaming is available to the customer.
   Relevant parameters:
   - roaming_type: international or domestic, if specified
   - destination: requested country or region, if specified

4. roaming_activation
   Purpose: Request activation of roaming.
   Relevant parameters:
   - roaming_type: international or domestic, if specified
   - destination: requested country or region, if specified

5. raise_service_ticket
   Purpose: Report a problem or raise a service request.
   Relevant parameters:
   - issue_type: category of the reported problem, if identifiable
   - description: description of the problem
   - service: affected telecom service, if identifiable

6. unsupported_request
   Purpose: Handle requests outside the supported scope.
   Relevant parameters: None.

Rules:
- Use only the six intent names listed above.
- Extract parameters that are explicitly stated or reasonably
  inferable from the user's request.
- Normalize values when appropriate. For example,
  "the last three months" can become "3 months".
- Do not invent customer-specific facts, account data,
  or information that cannot be inferred from the request.
- Do not include parameters that are irrelevant to the request.
- If a parameter is unavailable and cannot reasonably be
  inferred, omit it.
- If no parameters are relevant, return an empty object.

User request:
{user_input}
"""

    response = structured_llm.invoke(prompt)
    return response


# define the intent classification node
def classify_intent(state:SelfCareState) -> dict:
    prompt = f"""
You are the intent classifier for a telecom self-care application.

Identify the intent behind the user's request and extract any relevant parameters.

Choose exactly one intent from this catalog:

1. balance_inquiry
   Purpose: Check the customer's current balance.

2. call_detail_retrieval
   Purpose: Retrieve call history or call details for a specific duration.

3. roaming_eligibility
   Purpose: Check whether roaming is available to the customer or if the customer is eligible for roaming service.

4. roaming_activation
   Purpose: Request activation of roaming service.

5. raise_service_ticket
   Purpose: Report a problem or raise a service request for a customer.

6. unsupported_request
   Purpose: Handle requests outside the supported scope.

Use the intent names exactly as written above.
Do not invent new intent names.

If no additional parameters are needed, return an empty parameters object.
If the request is outside the supported scope, use unsupported_request.

User request:
{state["user_input"]}
"""
    response = structured_llm.invoke(prompt)
    return {"llm_response": response}
'''

if __name__ == "__main__":
    print(Supported_intents)
    print(Intent_names)

    valid_result = IntentResult (
        intent = "balance_enquiry",
        parameters={}
    )

    print(valid_result)

    print('testing an invalid intent')

    try:
        invalid_result = IntentResult (
            intent = "invalid_intent",
            parameters={}
        )

        print(invalid_result)

    except Exception as exc:
        print(type(exc).__name__)
        print(exc)




    
#    print(format_intent_classify())