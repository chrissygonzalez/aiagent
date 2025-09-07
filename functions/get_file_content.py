import os
from google.genai import types

MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    full_path = os.path.join(working_directory, file_path)
    abs_working = os.path.abspath(working_directory)
    abs_full = os.path.abspath(full_path)
    if not abs_full.startswith(abs_working):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_full):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    with open(abs_full, "r") as f:
        try:
            file_content_string = f.read(MAX_CHARS)
            file_size = os.path.getsize(abs_full)
            if file_size > MAX_CHARS:
                file_content_string = f'{file_content_string} [...File "{file_path}" truncated at 10000 characters]'
            return file_content_string
        except(err):
            return f"Error: {err}"
        

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads file content from file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file_path for the file, relative to the working directory. If not provided, returns an error string.",
            ),
        },
    ),
)