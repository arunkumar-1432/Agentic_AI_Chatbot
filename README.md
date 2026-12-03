# Python Agentic AI Chatbot — Stage 2
A Python-based Agentic AI Chatbot integrating Google Gemini, local Ollama fallback, supervisor routing, conversation memory, calculator functionality, CLI interaction, and a Streamlit dashboard.

## Features

- **Gemini AI:** Uses Google's Gemini API as the primary reasoning model.
- **Local AI fallback:** Uses Ollama (`llama3.2:3b`) when Gemini is unavailable.
- **Supervisor Agent:** Routes arithmetic requests to the calculator and other messages to the reasoning agent.
- **Calculator:** Performs supported arithmetic operations locally.
- **Conversation Memory:** Maintains conversation history with JSON file persistence.
- **Orchestrator:** Coordinates the supervisor, reasoning agent, calculator, and memory manager.
- **CLI:** Supports interactive chatbot commands.
- **Streamlit Dashboard:** Provides a browser-based chatbot interface.

## Setup (Windows PowerShell)

```powershell
python -m venv myenv
.\myenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Add your Google AI Studio API key to `.env`:

```env
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_MODEL=gemini-3.8-flash
MAX_MEMORY_MESSAGES=12
```

The model shown is the default configuration. Your `.env` file can override it. Use a model currently available to your Google AI Studio project.

Never share or commit your `.env` file.

## Ollama Setup

Install Ollama and ensure the local service is running.

Pull the configured model:

```powershell
ollama pull llama3.2:3b
```

Verify the model:

```powershell
ollama list
```

## Run the Chatbot

### Command-line interface

```powershell
python main.py
```

Available commands:

- `help` — Display commands.
- `history` — Display conversation history.
- `clear` — Clear conversation history.
- `exit` — Close the chatbot.

### Streamlit dashboard

```powershell
python -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Testing

Check installed dependencies:

```powershell
python -m pip check
```

Compile Python files:

```powershell
python -m compileall -q agents config core memory tools tests
```

Run unit tests:

```powershell
python -m unittest discover -s tests -v
```

Run installation and integration checks:

```powershell
python tests/test_installation.py
```

Test the Gemini API connection:

```powershell
python tests/test_api.py
```

Note: The Gemini API test makes a real API request and may be affected by API quota limits.

## Architecture

- **Supervisor Agent:** Determines whether a message should be handled by the calculator or reasoning agent.
- **Reasoning Agent:** Uses Gemini as the primary AI and Ollama as the local fallback.
- **Local Reasoning Agent:** Communicates with Ollama through its local HTTP API.
- **Memory Manager:** Stores conversation history in `memory/chat_history.json`.
- **Calculator:** Evaluates supported arithmetic expressions safely.
- **Orchestrator:** Coordinates the application components.
- **CLI:** Provides terminal-based interaction.
- **Dashboard:** Provides a Streamlit-based graphical interface.

## Technology Stack

- Python
- Google Gemini API
- Ollama
- Streamlit
- Python unittest
- JSON
- python-dotenv

## Project Scope

This implementation uses a Python-based orchestrator rather than LangGraph. LangGraph integration can be introduced as a separate future development stage.
