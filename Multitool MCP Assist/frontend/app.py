
import asyncio
import json
import sys
from pathlib import Path

import streamlit as st
import ollama

# Add project root to Python path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from client.ollama_service import run_chat


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Multi-Tool MCP Assistant",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "events" not in st.session_state:
    st.session_state.events = []

if "tools" not in st.session_state:
    st.session_state.tools = []

if "selected_model" not in st.session_state:
    st.session_state.selected_model = "qwen3"


# ==========================================
# PAGE HEADER
# ==========================================

st.title("🤖 Multi-Tool MCP Assistant")

st.caption(
    "Chat with your local Ollama model using "
    "your custom MCP server."
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("⚙️ Configuration")

    # Discover local Ollama models

    try:

        ollama_response = ollama.list()

        available_models = [
            item.model
            for item in ollama_response.models
        ]

    except Exception as error:

        available_models = []

        st.error(f"Ollama connection failed: {error}")

    if available_models:

        default_index = (
            available_models.index(st.session_state.selected_model)
            if st.session_state.selected_model in available_models
            else 0
        )

        selected_model = st.selectbox(
            "Select Ollama Model",
            available_models,
            index=default_index
        )

        st.session_state.selected_model = selected_model

    else:

        st.warning(
            "No Ollama models found. Start Ollama "
            "and download a model."
        )

        selected_model = st.text_input(
            "Model name",
            value=st.session_state.selected_model
        )

        st.session_state.selected_model = selected_model

    st.divider()

    st.subheader("MCP Server")

    st.success("Server configuration ready")

    st.caption("Multi Tool MCP Server")

    st.divider()

    st.subheader("Available Tools")

    if st.session_state.tools:

        for tool in st.session_state.tools:

            with st.expander(tool["name"]):

                st.write(tool["description"])

    else:

        st.info(
            "Tools will appear after the first connection."
        )

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.events = []
        st.rerun()


# ==========================================
# CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# LIVE TOOL LOGGING
# ==========================================
live_event_log = []

def display_event(event):

    live_event_log.append(event)

    event_type = event["type"]

    if event_type == "connection":

        log_placeholder.markdown(
            f"🔌 **MCP:** {event['message']}"
        )

    elif event_type == "discovery":

        tool_names = [
            tool["name"]
            for tool in event["tools"]
        ]

        st.session_state.tools = event["tools"]

        log_placeholder.markdown(
            "🔍 **Discovered MCP tools:**\n\n"
            + "\n".join(f"- `{name}`" for name in tool_names)
        )

    elif event_type == "llm":

        log_placeholder.markdown(
            f"🧠 **Ollama:** {event['message']}"
        )

    elif event_type == "tool_start":

        with log_placeholder.container():

            st.warning(
                f"🔧 Executing tool: `{event['name']}`"
            )

            st.markdown("**Tool arguments**")

            st.json(event["arguments"])

    elif event_type == "tool_result":

        with log_placeholder.container():

            if event["is_error"]:

                st.error(
                    f"Tool failed: {event['name']}"
                )

            else:

                st.success(
                    f"Tool completed: {event['name']}"
                )

            st.markdown("**Tool result**")

            st.code(
                event["result"],
                language="text"
            )

    elif event_type == "tool_error":

        with log_placeholder.container():

            st.error(
                f"Tool error: {event['name']}"
            )

            st.code(event["error"])

    elif event_type == "warning":

        log_placeholder.warning(event["message"])

    elif event_type == "complete":

        log_placeholder.success(event["message"])

    log_placeholder.code(
        json.dumps(
            live_event_log,
            indent=2,
            ensure_ascii=False,
            default=str
        ),
        language="json"
    )

# ==========================================
# CHAT INPUT
# ==========================================

user_query = st.chat_input(
    "Ask something... e.g. Calculate 100 * 25"
)


if user_query:

    if not st.session_state.selected_model:

        st.error("Please select an Ollama model.")

        st.stop()

    # Display user question

    with st.chat_message("user"):

        st.markdown(user_query)

    # Display assistant response

    with st.chat_message("assistant"):

        response_placeholder = st.empty()

        # Tool execution activity

        with st.expander(
            "🔧 MCP Tool Execution Logs",
            expanded=True
        ):

            log_placeholder = st.empty()

            try:

                with st.spinner("Processing your request..."):

                    result = asyncio.run(

                        run_chat(

                            user_query=user_query,

                            chat_history=st.session_state.messages,

                            model=st.session_state.selected_model,

                            on_event=display_event

                        )

                    )

                answer = result["answer"]

                # Save conversation

                st.session_state.messages = result["history"]

                # Save execution logs

                st.session_state.events = result["events"]

                # Update discovered tools

                st.session_state.tools = [

                    {
                        "name": tool.name,
                        "description": tool.description or ""
                    }

                    for tool in result["tools"]

                ]

                response_placeholder.markdown(answer)

            except Exception as error:

                response_placeholder.error(
                    f"Something went wrong: {error}"
                )

                st.session_state.events = []

