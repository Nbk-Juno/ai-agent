import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING, description="Path to the file to write."
            ),
            "content": types.Schema(
                type=types.Type.STRING, description="Content to write into the file."
            ),
        },
    ),
)


def write_file(working_directory, file_path, content):
    target_path = os.path.abspath(os.path.join(working_directory, file_path))
    abs_working_path = os.path.abspath(working_directory)

    if not target_path.startswith(abs_working_path):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    try:
        dir_name = os.path.dirname(target_path)
        os.makedirs(dir_name, exist_ok=True)

        with open(target_path, "w") as f:
            f.write(content)

        return (
            f'Successfully wrote to "{target_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error: {e}"
