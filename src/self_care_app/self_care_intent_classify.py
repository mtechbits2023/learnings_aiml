from typing import Literal
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from intent_catalog import INTENT_CATALOG


Supported_intents = tuple(INTENT_CATALOG.keys())
Intent_names = Literal[*Supported_intents]


# define the structured output schema
class IntentResult (BaseModel):
    intent: Intent_names
    parameters: dict[str, str]

class FollowUpParameterResult(BaseModel):
    parameters: dict[str, str] = Field(default_factory=dict)

# connect to our locally hosted model
llm = ChatOllama(
    model="llama3.1:8b",
    temperature = 0
)

structured_llm = llm.with_structured_output(IntentResult)
follow_up_llm = llm.with_structured_output(FollowUpParameterResult)

def format_intent_classify() -> str :
    catalog_lines = []

    for intent_name, details in INTENT_CATALOG.items():
        catalog_lines.append(f"Intent: {intent_name}")

        for detail_key, detail_value in details.items():

            if "description" in detail_key.lower():
                catalog_lines.append(
                    f"Description: {detail_value}"
                )
            
            elif "parameters" in detail_key.lower():
                catalog_lines.append("Relevant parameters:")

                if detail_value:
                    for param_key, param_value in detail_value.items():
                        description = param_value["description"]
                        required = param_value["required"]

                        catalog_lines.append(
                            f"   - {param_key}:  {description}  (required: {required})"
                        )
                else:
                    catalog_lines.append("   - None")

        catalog_lines.append("")

    return "\n".join(catalog_lines)

def validate_required_parameter(result: IntentResult) -> list[str]:
    missing_parameter = []

    intent_details = INTENT_CATALOG[result.intent]
    parameter_definition = intent_details["parameters"]

    for param_name, param_values in parameter_definition.items():

        if not param_values["required"]:
            continue

        value = result.parameters.get(param_name)

        if  value is None:
            missing_parameter.append(param_name)
            continue

        normalized_vale = value.strip().lower()

        if normalized_vale in {
            "",
            "not specified",
            "unknown",
            "none",
            "n/a"
        }:
            missing_parameter.append(param_name)

    return missing_parameter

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
- Extract parameter values that are explicitly stated or
  reasonably inferable from the user's request.
- Normalize parameter values when appropriate. For example,
  "the last three months" can become "3 months".
- Do not invent customer-specific facts, account data,
  or information that cannot be inferred from the request.
- Do not include parameters that are irrelevant to the request.
- Include optional parameters when relevant information is
  available in the user's request.
- The catalog marks each parameter as required or optional.
- The required flag describes a business requirement; it does
  not authorize you to invent a missing parameter value.
- If a parameter is unavailable and cannot reasonably be
  inferred, omit it from the parameters dictionary, even when
  that parameter is required.
- If no parameters are relevant or available, return an
  empty parameters dictionary.
- If the request is outside the supported telecom self-care
  scope, select unsupported_request and return an empty
  parameters dictionary.

User request:
{user_input}
"""

    response = structured_llm.invoke(prompt)
    return response

def interpret_follow_up(
        original_request: str,
        current_intent: Intent_names,
        current_parameters: dict[str, str],
        missing_parameters: list[str],
        clarification_question: str,
        user_reply: str
) -> FollowUpParameterResult:
    prompt = f'''

You are interpreting a user's response to a clarification question
in a telecom self-care application.

Original user request:
{original_request}

Current intent:
{current_intent}

Previously extracted parameters:
{current_parameters}

Required parameters still missing:
{missing_parameters}

Clarification question asked by the assistant:
{clarification_question}

User's latest response:
{user_reply}

Instructions:
1. Interpret the latest response in the context of the original request
   and the clarification question.
2. Extract parameter values explicitly stated or reasonably inferable
   from the user's latest response.
3. Return only newly identified parameter values.
4. Do not repeat previously extracted parameter values unless the
   latest response explicitly corrects or changes them.
5. Do not invent values or treat an unanswered parameter as supplied.
6. If the user provides multiple relevant parameter values, extract
   all of them.
7. Use the canonical parameter names from the current intent's
   parameter definitions.
8. If no relevant parameter can be extracted, return an empty
   parameters dictionary.
9. Do not classify this message as a new, independent request.

'''
    response = follow_up_llm.invoke(prompt)

    #print("Response type:", type(response))
    #print("Response object:", response)    
    #print("Is FollowUpParameterResult:",
    #    isinstance(response, FollowUpParameterResult)
    #)
    return response

    
if __name__ == "__main__":

    result = interpret_follow_up(
        original_request="I want to activate international roaming.",
        current_intent="roaming_activation",
        current_parameters={
            "roaming_type": "international"
        },
        missing_parameters=["destination"],
        clarification_question=(
            "Which country or region would you like to use "
            "international roaming in?"
        ),
        user_reply="I'm not sure yet.",
    )

    print(result)

    print(result.model_dump())    

    '''
    test_cases = [
        IntentResult(
            intent="roaming_activation",
            parameters={
                "roaming_type": "international",
                "destination": "Singapore",
            },
        ),
        IntentResult(
            intent="roaming_activation",
            parameters={
                "roaming_type": "international",
                "destination": "not specified",
            },
        ),        
        IntentResult(
            intent="roaming_activation",
            parameters={
                "roaming_type": "international",
            },
        ),
        IntentResult(
            intent="roaming_activation",
            parameters={
                "roaming_type": "international",
                "destination": "   ",
            },
        ),        
    ]

    for index, result in enumerate(test_cases, start=1):
        missing = validate_required_parameter(result)
        print("Test case: ", index)
        print("Intent: ", result.intent)
        print("Parameters: ", result.parameters)
        print("Missing parameters: ", missing)

    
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
    
    
    print(format_intent_classify())
    '''