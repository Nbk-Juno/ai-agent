import sys
import os
from config import *
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)


def run_agent(client, user_prompt, verbose):
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    max_iters = 20

    for step in range(max_iters):
        try:
            response = generate_content(client, messages, user_prompt, verbose)
        except Exception as e:
            print(f"Error: {e}")
            break

        for candidate in response.candidates:
            messages.append(candidate.content)

        tool_results = []

        if response.function_calls:
            for fc in response.function_calls:
                result_msg = call_function(fc, verbose=verbose)

                if not result_msg.parts:
                    raise RuntimeError("call_function returned Content without parts")

                part = result_msg.parts[0]
                tool_results.append(part)

        if tool_results:
            messages.append(types.Content(role="user", parts=tool_results))

        if (not response.function_calls) and response.text:
            print("Final response:")
            print(response.text)
            break

    else:
        print("Max iterations reached (agent stopped)")


def main():
    load_dotenv()

    args = sys.argv[1:]
    verbose = "--verbose" in args

    args = [arg for arg in args if arg != "--verbose"]

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here"')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    run_agent(client, user_prompt, verbose)


def generate_content(client, messages, user_prompt, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=SYSTEM_PROMPT
        ),
    )

    if verbose:
        print(f"User prompt: {user_prompt}")
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    return response


def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = dict(function_call_part.args or {})

    function_args["working_directory"] = "./calculator"

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    func = function_map[function_name]
    function_result = func(**function_args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )


if __name__ == "__main__":
    main()
