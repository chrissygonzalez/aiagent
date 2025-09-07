import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    full_path = os.path.join(working_directory, directory)
    abs_working = os.path.abspath(working_directory)
    abs_full = os.path.abspath(full_path)
    if not abs_full.startswith(abs_working):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(abs_full):
        return f'Error: "{directory}" is not a directory'

    result = f"Result for '{directory}' directory:\n"
    contents = os.listdir(abs_full)
    for file in contents:
        result += f" - {file}: file_size={
            os.path.getsize(os.path.join(abs_full, file))
            } bytes, is_dir={
                os.path.isdir(os.path.join(abs_full, file))
                }\n"

    return result

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)