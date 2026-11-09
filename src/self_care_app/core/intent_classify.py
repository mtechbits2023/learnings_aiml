from typing import Literal
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from .intent_catalog import INTENT_CATALOG


Supported_intents = tuple(INTENT_CATALOG.keys())
Intent_names = Literal[*Supported_intents]


# define the structured output schema
class IntentResult (BaseModel):
    intent: Intent_names
    parameters: dict[str, str]

##class FollowUpParameterResult(BaseModel):
#    parameters: dict[str, str] = Field(default_factory=dict)
class FollowUpResult(BaseModel):
    parameters:dict[str, str] = Field(default_factory=dict)
    parameter_status: dict[str, Literal[
        "answered",
        "not_sure",
        "irrelevant"
    ]] = Field(default_factory=dict)


# connect to our locally hosted model
llm = ChatOllama(
    model="llama3.1:8b",
    temperature = 0
)

structured_llm = llm.with_structured_output(IntentResult)
follow_up_llm = llm.with_structured_output(FollowUpResult)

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

        if value is None:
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

    #print("\n========== FORMATTED INTENT CATALOG ==========")
    #print(catalog_text)
    #print("================================================")    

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

Parameter extraction rules:
- Extract parameter values only when explicitly stated
   or clearly inferable from the user's request.
- Do not invent values to populate required parameters.
- A parameter being required does not mean you should
   automatically populate it.
- For destination, extract a specific country or region.
   Generic expressions such as "all", "everywhere",
   "international", and "worldwide" are not valid destinations.
- If a required parameter cannot be identified, omit it
   from the parameters dictionary.

Examples of correct parameter extraction:

Example 1:
User: I want to check international roaming availability.

Output:
{{
    "intent": "roaming_eligibility",
    "parameters": {{
        "roaming_type": "international"
    }}
}}

Example 2:
User: I want to activate international roaming in Singapore.

Output:
{{
    "intent": "roaming_activation",
    "parameters": {{
        "roaming_type": "international",
        "destination": "Singapore"
    }}
}}

Example 3:
User: I want to activate my international roaming.

Output:
{{
    "intent": "roaming_activation",
    "parameters": {{
        "roaming_type": "international"
    }}
}}

Example 4:
User: Check domestic roaming availability in Karnataka.

Output:
{{
    "intent": "roaming_eligibility",
    "parameters": {{
        "roaming_type": "domestic",
        "destination": "Karnataka"
    }}
}}

User request:
{user_input}
"""

    #print("\n========== COMPLETE CLASSIFICATION PROMPT ==========")
    #print(prompt)
    #print("=====================================================")

    response = structured_llm.invoke(prompt)
    return response

def interpret_follow_up(
        original_request: str,
        current_intent: Intent_names,
        current_parameters: dict[str, str],
        missing_parameters: list[str],
        clarification_question: str,
        user_reply: str
) -> FollowUpResult:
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
2. Extract parameter values only when the user explicitly and clearly provides them in the latest response.
 Do not infer, assume, predict, or reuse values from previous requests, previous examples, or conversational context.
  If the latest response does not clearly provide a value for the requested parameter, do not populate it..
  Previous parameters provide context, not permission to reuse or invent values.
  Examples in the prompt are illustrative only and must never influence extraction.
  An unrelated question must be classified as irrelevant.  
3. Return only newly identified parameter values.
4. For every parameter addressed in the latest response,
   assign one of these statuses:
   - answered: A valid parameter value was supplied.
   - not_sure: The user explicitly indicates that they don't know
     or cannot provide the information.
   - irrelevant: The response does not address the clarification.
5. Do not invent values or treat an unanswered parameter as supplied.
6. If the user provides multiple relevant parameter values, extract
   all of them.
7. Use the canonical parameter names from the current intent's
   parameter definitions.
8. If no relevant parameter can be extracted, return an empty
   parameters dictionary.
9. Do not classify this message as a new, independent request.

Expected output structure:
{{
    "parameters": {{
        "destination": "Japan"
    }},
    "parameter_status": {{
        "destination": "answered"
    }}
}}

Important:
- "parameters" must contain only parameter names and their extracted values.
- "parameter_status" must contain parameter names and their corresponding statuses.
- Never put "status", "parameter_status", or status values
  inside the "parameters" dictionary.

'''

    #print("\n========== COMPLETE FOLLOW UP PROMPT ==========")
    #print(prompt)
    #print("================================================")    

    response = follow_up_llm.invoke(prompt)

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