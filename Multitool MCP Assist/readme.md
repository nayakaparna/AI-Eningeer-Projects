# 🤖 Ollama Multi-Tool MCP Assistant

A local AI-powered multi-tool assistant built using **Ollama, Model Context Protocol (MCP), Python, and Streamlit**.

This project demonstrates how a locally running Large Language Model (LLM) can interact with external tools through an MCP server. Users can ask questions in a Streamlit chat interface, and the Ollama model can intelligently decide when to invoke available MCP tools to complete tasks.

The application also provides live tool execution logs, including tool names, arguments, execution results, and errors.

---

## 🚀 Features

- **Local LLM Integration:** Uses Ollama to run models locally.
- **MCP Server:** Implements a custom MCP server using the Python MCP SDK.
- **Multi-Tool Support:** Provides calculator, date-time, and workspace file management tools.
- **Automatic Tool Calling:** The LLM decides which tools to invoke based on the user's request.
- **Streamlit Frontend:** Provides an interactive chat interface.
- **Live Execution Logs:** Displays MCP connection events, tool discovery, tool arguments, results, and errors.
- **Model Selection:** Allows users to select an available Ollama model.
- **Conversation History:** Maintains chat history during the Streamlit session.
- **Local Execution:** Runs the LLM and MCP server locally.

---

## 🏗️ Project Architecture

```text
User
  |
  v
Streamlit Frontend
  |
  v
Ollama Service
  |
  +----------------------+
  |                      |
  v                      v
Ollama LLM           MCP Client
  |                      |
  |                  MCP Server
  |                      |
  |             +--------+--------+
  |             |        |        |
  |             v        v        v
  |         Calculator  Date/Time  File Tools
  |                                |
  |                                v
  |                            Workspace
  | 
  +------ Tool Calling Loop ------+
                 |
                 v
          Final Response
                 |
                 v
          Streamlit Chat UI
```

### How It Works

1. The user enters a question in the Streamlit chat interface.
2. The Ollama service connects to the custom MCP server.
3. The MCP client discovers the tools exposed by the server.
4. The discovered MCP tools are converted into Ollama-compatible tool definitions.
5. The user's question and available tools are sent to the Ollama model.
6. The model decides whether a tool is required.
7. If a tool is required, the MCP client executes it.
8. The tool result is returned to the Ollama model.
9. The model generates a final response using the tool result.
10. Streamlit displays the answer and execution logs.

---

## 📁 Project Structure

```text
ollama-mcp-project/
│
├── mcp_server/
│   └── server.py
│
├── client/
│   ├── ollama_client.py
│   └── ollama_service.py
│
├── frontend/
│   └── app.py
│
├── workspace/
│   └── (Files managed by MCP tools)
│
├── .venv/
│
├── .env
├── .gitignore
├── mcp.json
├── requirements.txt
└── README.md
```

### Folder Description

| Folder/File | Description |
|---|---|
| `mcp_server/` | Contains the custom MCP server implementation. |
| `server.py` | Defines the tools exposed through MCP. |
| `client/` | Contains the Ollama client and MCP integration logic. |
| `ollama_client.py` | Contains Ollama client-related functionality. |
| `ollama_service.py` | Connects Ollama with MCP and manages tool execution. |
| `frontend/` | Contains the Streamlit user interface. |
| `app.py` | Main Streamlit application. |
| `workspace/` | Directory used by MCP file management tools. |
| `mcp.json` | MCP Inspector server configuration. |
| `requirements.txt` | Python project dependencies. |

---

## 🛠️ Technologies Used

- **Python** – Core programming language.
- **Ollama** – Runs local Large Language Models.
- **MCP (Model Context Protocol)** – Standardized communication between AI applications and tools.
- **MCP Python SDK** – Implements the MCP server and client.
- **Streamlit** – Builds the interactive web interface.
- **JSON** – Exchanges tool definitions, arguments, and results.

---

## 🔧 Available MCP Tools

The MCP server exposes the following tools:

| Tool | Description |
|---|---|
| `calculator` | Performs mathematical calculations. |
| `get_current_datetime` | Retrieves the current date and time. |
| `list_workspace_files` | Lists files available in the workspace. |
| `read_text_file` | Reads the contents of a text file. |
| `write_text_file` | Creates or updates a text file in the workspace. |

The Ollama model selects the appropriate tool based on the user's request.

---

## 📋 Prerequisites

Make sure the following software is installed:

1. Python 3.11 or later
2. Ollama
3. Git (optional)

Download Ollama:

https://ollama.com/download

---

## 📦 Installation and Setup

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
```

Navigate to the project directory:

```bash
cd ollama-mcp-project
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
.venv\Scripts\activate.bat
```

### Step 3: Install Dependencies

Create a `requirements.txt` file containing:

```text
mcp[cli]
ollama
streamlit
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Step 4: Download an Ollama Model

Start Ollama and download a model:

```bash
ollama pull qwen3
```

Verify the installed models:

```bash
ollama list
```

You can use other Ollama models that support tool calling.

---

## ▶️ Running the Application

### Step 1: Start Ollama

Make sure Ollama is running.

You can verify the connection using:

```bash
ollama list
```

### Step 2: Start the Streamlit Frontend

From the project root directory, execute:

```bash
python -m streamlit run frontend/app.py
```

The application will open in your browser:

```text
http://localhost:8501
```

**Note:** The Streamlit application starts the MCP server automatically through the MCP client. You do not need to start the MCP server separately.

---

## 🧪 Example Queries

Try the following questions in the chat interface.

### Calculator

```text
Calculate 125 * 48
```

```text
What is the square root of 144?
```

### Date and Time

```text
What is the current date and time?
```

### Workspace File Management

```text
List all files in my workspace.
```

```text
Read the contents of notes.txt.
```

```text
Create a file named summary.txt with the content:
This is my first MCP file.
```

The model will identify the appropriate MCP tool and execute it.

---

## 🔍 MCP Inspector (Optional)

You can also inspect and test your MCP server independently using MCP Inspector.

Example configuration in `mcp.json`:

```json
{
  "mcpServers": {
    "multi-tool-mcp-server": {
      "type": "stdio",
      "command": "python",
      "args": [
        "mcp_server/server.py"
      ]
    }
  }
}
```

Run MCP Inspector:

```bash
npx @modelcontextprotocol/inspector --config ./mcp.json
```

Use the Inspector interface to inspect available tools, view their input schemas, and test tool execution.

---

## 🔐 Security Considerations

- File operations should be restricted to the designated workspace directory.
- Avoid exposing sensitive files or credentials through MCP tools.
- Do not execute arbitrary Python code or shell commands through tools.
- Validate tool arguments before execution.
- Be careful when using file-writing tools because they may overwrite existing files.
- Keep API keys and credentials out of source code and version control.

---

## 🧠 Key Concepts Demonstrated

This project demonstrates the following concepts:

- Model Context Protocol (MCP)
- MCP Server and MCP Client
- Tool discovery
- LLM function/tool calling
- Ollama local model integration
- AI-driven tool selection
- Tool execution and result handling
- Streamlit application development
- Integration of LLMs with external tools

---

## 🎯 Learning Objectives

The primary objective of this project is to understand how to build a local AI assistant capable of interacting with multiple tools using MCP.

It provides practical experience in:

1. Creating a custom MCP server.
2. Defining and exposing multiple tools.
3. Connecting an MCP client to an MCP server.
4. Integrating MCP tools with Ollama.
5. Implementing an LLM tool-calling loop.
6. Building a Streamlit frontend.
7. Monitoring tool execution through logs.

---

## 🚀 Future Enhancements

- Add more MCP tools.
- Support multiple MCP servers.
- Add support for additional local LLMs.
- Implement persistent conversation memory.
- Add authentication and user management.
- Improve tool execution monitoring.
- Add tool execution confirmation for file operations.
- Support multiple simultaneous tool calls.

---

## 👨‍💻 Author

Built as a hands-on learning project to explore local LLMs, MCP, tool calling, and AI application development.

---

**Built with Python, Ollama, MCP, and Streamlit.**