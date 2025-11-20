import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional arguments and returns the output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of string arguments passed to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    if args is None:
        args = []

    working_abs = os.path.abspath(working_directory)
    target_path = os.path.abspath(os.path.join(working_directory, file_path))
    target_dir = os.path.dirname(target_path)

    if not target_path.startswith(working_abs):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.exists(target_path):
        return f'Error: File "{file_path}" not found.'

    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        cmd = ["python3", file_path] + args

        completed_process = subprocess.run(
            cmd, capture_output=True, cwd=target_dir, timeout=30, text=True
        )

        stdout = completed_process.stdout.strip()
        stderr = completed_process.stderr.strip()

        if not stdout and not stderr:
            return "No output produced"

        output = ""
        if stdout:
            output += f"STDOUT:\n{stdout}\n"
        if stderr:
            output += f"STDERR:\n{stderr}\n"
        if completed_process.returncode != 0:
            output += f"Process exited with code {completed_process.returncode}"

        return output.strip()

    except Exception as e:
        return f"Error: executing Pythong file: {e}"
