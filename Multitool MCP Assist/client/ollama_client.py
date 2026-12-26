
import asyncio
import json
import sys

from pathlib import Path

import ollama

from mcp import Client, StdioServerParameters
from mcp.types import TextContent


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

SERVER_PATH = PROJECT_DIR / "server" / "server.py"

OLLAMA_MODEL = "qwen3:1.7b"


# ==========================================
# CONVERT MCP TOOLS TO OLLAMA TOOLS
# ==========================================

def convert_mcp_tools(mcp_tools):

    ollama_tools = []

    for tool in mcp_tools:

        ollama_tools.append({

            "type": "function",

            "function": {

                "name": tool.name,

                "description": tool.description or "",

                "parameters": tool.input_schema

            }

        })

    return ollama_tools


# ==========================================
# CONVERT MCP RESULT TO TEXT
# ==========================================

def convert_tool_result(result):

    if result.structured_content is not None:

        return json.dumps(
            result.structured_content,
            ensure_ascii=False
        )

    text_parts = []

    for block in result.content:

        if isinstance(block, TextContent):
            text_parts.append(block.text)

    return "\n".join(text_parts)


# ==========================================
# CHAT WITH OLLAMA
# ==========================================

async def chat_with_ollama(mcp_client, user_query):

    # 1. Get tools dynamically from MCP server

    mcp_response = await mcp_client.list_tools()

    mcp_tools = mcp_response.tools

    print("\nAvailable MCP tools:")

    for tool in mcp_tools:
        print("-", tool.name)

    # 2. Convert MCP tools into Ollama format

    ollama_tools = convert_mcp_tools(mcp_tools)

    # 3. Prepare conversation

    messages = [
        {
            "role": "user",
            "content": user_query
        }
    ]

    # 4. Tool-calling loop

    for iteration in range(5):

        response = ollama.chat(

            model=OLLAMA_MODEL,

            messages=messages,

            tools=ollama_tools

        )

        # Add assistant response

        messages.append(response.message)

        tool_calls = response.message.tool_calls

        # 5. No tool call: return final response

        if not tool_calls:

            print("\nAssistant:", response.message.content)

            return

        # 6. Execute requested MCP tools

        for tool_call in tool_calls:

            tool_name = tool_call.function.name

            arguments = tool_call.function.arguments

            print(f"\nCalling MCP tool: {tool_name}")

            print("Arguments:", arguments)

            # MCP tool execution

            result = await mcp_client.call_tool(

                tool_name,

                arguments

            )

            tool_output = convert_tool_result(result)

            if result.is_error:
                tool_output = "Tool error: " + tool_output

            print("Tool result:", tool_output)

            # 7. Send tool response back to Ollama

            messages.append({

                "role": "tool",

                "tool_name": tool_name,

                "content": tool_output

            })

    print("\nMaximum tool-calling iterations reached.")


# ==========================================
# MAIN FUNCTION
# ==========================================

async def main():

    # Launch MCP server as a subprocess

    server_parameters = StdioServerParameters(

        command=sys.executable,

        args=[str(SERVER_PATH)]

    )

    async with Client(server_parameters) as mcp_client:

        print("\nConnected to MCP server!")

        print("Ollama model:", OLLAMA_MODEL)

        print("\nType 'exit' to quit.")

        while True:

            user_query = input("\nYou: ").strip()

            if user_query.lower() in ["exit", "quit"]:

                print("Goodbye!")

                break

            if not user_query:
                continue

            try:

                await chat_with_ollama(
                    mcp_client,
                    user_query
                )

            except Exception as error:

                print("\nError:", error)


if __name__ == "__main__":

    asyncio.run(main())
