import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python import schema_run_python_file
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client= genai.Client(api_key=api_key)
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)

def main():
    verbose = len(sys.argv) == 3 and sys.argv[2] == "--verbose"

    if len(sys.argv) == 1:
        print("Error! Please provide a prompt")
        sys.exit(1)

    user_prompt = sys.argv[1]
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    for num in range(0, 19):
        try:
            content = generate_content(user_prompt, messages, verbose)
            if content:
                print("Final response:")
                print(content)
                break
        except Exception as e:
            pass
            # print(e)

def generate_content(user_prompt, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    if response.candidates:
        for c in response.candidates:
            messages.append(c.content)

    if not response.function_calls:
        return response.text

    function_responses = []
    for f in response.function_calls:
        result = call_function(f, verbose)
        if not result.parts or not result.parts[0].function_response:
            raise Exception("Fatal error")

        if verbose:
            print(f"-> {result.parts[0].function_response.response}")

        function_responses.append(result.parts[0])

    if not function_responses:
        raise Exception ("no responses generated")

    message = types.Content(parts=function_responses, role="user")
    messages.append(message)


if __name__ == "__main__":
    main()
