
import ast
import json
import operator
from datetime import datetime
from pathlib import Path

from mcp.server import MCPServer


# ==========================================
# MCP SERVER INITIALIZATION
# ==========================================

mcp = MCPServer(
    "Multi Tool MCP Server",
    instructions="A general-purpose server providing calculator, "
                 "date-time and workspace file management tools."
)


# ==========================================
# WORKSPACE CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

WORKSPACE = PROJECT_DIR / "workspace"

WORKSPACE.mkdir(exist_ok=True)


def get_safe_path(relative_path: str) -> Path:
    """
    Ensure file operations stay inside workspace.
    """

    base_path = WORKSPACE.resolve()

    target_path = (base_path / relative_path).resolve()

    try:
        target_path.relative_to(base_path)
    except ValueError:
        raise ValueError("Access outside workspace is not allowed.")

    return target_path


# ==========================================
# TOOL 1: CALCULATOR
# ==========================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}


def evaluate_expression(node):

    if isinstance(node, ast.Expression):
        return evaluate_expression(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Only numeric values are allowed.")
        return node.value

    if isinstance(node, ast.BinOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported mathematical operator.")

        left = evaluate_expression(node.left)
        right = evaluate_expression(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        result = operation(left, right)

        if abs(result) > 1e100:
            raise ValueError("Result is too large.")

        return result

    if isinstance(node, ast.UnaryOp):

        operation = UNARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operator.")

        return operation(evaluate_expression(node.operand))

    raise ValueError("Invalid mathematical expression.")


@mcp.tool()
def calculator(expression: str) -> str:
    """
    Perform mathematical calculations.

    Supports addition, subtraction, multiplication,
    division, modulo, floor division and exponentiation.
    """

    tree = ast.parse(expression, mode="eval")

    result = evaluate_expression(tree)

    return str(result)


# ==========================================
# TOOL 2: CURRENT DATE AND TIME
# ==========================================

@mcp.tool()
def get_current_datetime() -> str:
    """
    Get the current local date and time.
    """

    return datetime.now().astimezone().isoformat(
        timespec="seconds"
    )


# ==========================================
# TOOL 3: LIST WORKSPACE FILES
# ==========================================

@mcp.tool()
def list_workspace_files(subpath: str = ".") -> str:
    """
    List files and folders inside the workspace.

    Args:
        subpath: Relative folder path inside workspace.
    """

    directory = get_safe_path(subpath)

    if not directory.exists():
        return "Directory does not exist."

    if not directory.is_dir():
        return "The specified path is not a directory."

    files = []

    for item in directory.iterdir():

        files.append({
            "name": item.name,
            "type": "directory" if item.is_dir() else "file"
        })

    return json.dumps(files, indent=2)


# ==========================================
# TOOL 4: READ TEXT FILE
# ==========================================

@mcp.tool()
def read_text_file(relative_path: str) -> str:
    """
    Read a UTF-8 text file inside the workspace.

    Args:
        relative_path: Relative path of the file.
    """

    file_path = get_safe_path(relative_path)

    if not file_path.exists():
        return "File does not exist."

    if not file_path.is_file():
        return "The specified path is not a file."

    return file_path.read_text(encoding="utf-8")


# ==========================================
# TOOL 5: WRITE TEXT FILE
# ==========================================

@mcp.tool()
def write_text_file(
    relative_path: str,
    content: str
) -> str:
    """
    Create or overwrite a UTF-8 text file inside workspace.

    Args:
        relative_path: Relative path of the file.
        content: Text content to write.
    """

    file_path = get_safe_path(relative_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path.write_text(
        content,
        encoding="utf-8"
    )

    return f"File successfully saved: {relative_path}"


# ==========================================
# START MCP SERVER
# ==========================================

if __name__ == "__main__":
    mcp.run()
