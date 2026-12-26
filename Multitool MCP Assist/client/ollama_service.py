
import json
import sys
from pathlib import Path
from typing import Callable, Optional

import ollama

from mcp import Client, StdioServerParameters
from mcp.types import TextContent


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SERVER_PATH = PROJECT_ROOT / "server" / "server.py"

DEFAULT_MODEL = "qwen3:1.7b"


# ==========================================
# MCP TOOL CONVERSION
# ==========================================

def convert_mcp_tools(mcp_tools):
    """
    Convert MCP tool definitions into Ollama format.
    """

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
# MCP RESULT CONVERSION
# ==========================================

def convert_tool_result(result):

    if result.structured_content is not None:

        return json.dumps(
            result.structured_content,
            ensure_ascii=False,
            default=str
        )

    text_parts = []

    for block in result.content:

        if isinstance(block, TextContent):
            text_parts.append(block.text)

    return "\n".join(text_parts)


# ==========================================
# MAIN CHAT SERVICE
# ==========================================

async def run_chat(
    user_query: str,
    chat_history: list,
    model: str = DEFAULT_MODEL,
    on_event: Optional[Callable] = None
):
    """
    Connect to MCP server and execute Ollama tool calls.

    Args:
        user_query: User's question.
        chat_history: Previous conversation messages.
        model: Ollama model name.
        on_event: Callback for frontend execution logs.

    Returns:
        Assistant response, updated history and tool logs.
    """

    events = []

    def log_event(event_type, **details):

        event = {
            "type": event_type,
            **details
        }

        events.append(event)

        if on_event:
            on_event(event)

    # Launch MCP server using current Python environment

    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    log_event(
        "connection",
        message="Starting MCP server..."
    )

    # Establish MCP connection

    async with Client(server_parameters) as mcp_client:

        log_event(
            "connection",
            message="Connected to MCP server successfully."
        )

        # Discover available MCP tools

        tool_response = await mcp_client.list_tools()

        mcp_tools = tool_response.tools

        log_event(
            "discovery",
            tools=[
                {
                    "name": tool.name,
                    "description": tool.description or ""
                }
                for tool in mcp_tools
            ]
        )

        # Convert tools for Ollama

        ollama_tools = convert_mcp_tools(mcp_tools)

        # Create a conversation copy

        messages = [
            {"role": item["role"], "content": item["content"]}
            for item in chat_history
        ]

        messages.append({
            "role": "user",
            "content": user_query
        })

        # Tool-calling loop

        max_iterations = 5

        for iteration in range(max_iterations):

            log_event(
                "llm",
                message=f"Sending request to {model}..."
            )

            response = ollama.chat(
                model=model,
                messages=messages,
                tools=ollama_tools
            )

            assistant_message = response.message

            tool_calls = assistant_message.tool_calls or []

            # No more tools required

            if not tool_calls:

                final_answer = assistant_message.content or (
                    "The model returned no text response."
                )

                messages.append({
                    "role": "assistant",
                    "content": final_answer
                })

                log_event(
                    "complete",
                    message="Response generated successfully."
                )

                return {
                        "answer": final_answer,
                        "history": (
                            [
                                {"role": item["role"], "content": item["content"]}
                                for item in chat_history
                            ]
                            + [
                                {"role": "user", "content": user_query},
                                {"role": "assistant", "content": final_answer}
                            ]
                        ),
                        "events": events,
                        "tools": mcp_tools
                    }

            # Preserve the assistant tool-call message

            messages.append(assistant_message)

            # Execute each requested MCP tool

            for tool_call in tool_calls:

                tool_name = tool_call.function.name

                arguments = tool_call.function.arguments

                log_event(
                    "tool_start",
                    name=tool_name,
                    arguments=arguments
                )

                try:

                    # Execute tool through MCP

                    result = await mcp_client.call_tool(
                        tool_name,
                        arguments
                    )

                    tool_output = convert_tool_result(result)

                    if result.is_error:

                        tool_output = "MCP tool error: " + tool_output

                    log_event(
                        "tool_result",
                        name=tool_name,
                        result=tool_output,
                        is_error=result.is_error
                    )

                except Exception as error:

                    tool_output = f"Tool execution failed: {error}"

                    log_event(
                        "tool_error",
                        name=tool_name,
                        error=str(error)
                    )

                # Send result back to Ollama

                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": tool_output
                })

        # Maximum iterations reached

        log_event(
            "warning",
            message="Maximum tool-calling iterations reached."
        )

        # Ask the model to summarize the available results
        # without requesting further tool calls.

        response = ollama.chat(
            model=model,
            messages=messages
        )

        final_answer = response.message.content or (
            "Tool execution finished, but no final response was generated."
        )

        messages.append({
            "role": "assistant",
            "content": final_answer
        })

        return {
            "answer": final_answer,
            "history": messages,
            "events": events,
            "tools": mcp_tools
        }
