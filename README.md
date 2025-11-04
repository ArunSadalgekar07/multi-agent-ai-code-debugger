# Multi-Agent AI Code Debugger

A sophisticated Python code debugging and analysis tool powered by Ollama's LLaMA-3 model, built with Streamlit. This application provides real-time code analysis, debugging, and quality assessment without requiring internet connectivity or API keys.

## 🚀 Features

- **Live Code Execution**: Run Python code and see immediate results
- **Multi-Agent Analysis**:
  - Parser Agent: Analyzes code for syntax and logical issues
  - Fixer Agent: Automatically fixes identified problems
  - Quality Analyzer: Evaluates code quality and provides ratings
- **Debug History**: Keep track of previous debugging sessions
- **Local Execution**: Runs completely offline using Ollama
- **SQLite Database**: Stores debugging history for future reference

## 📋 Prerequisites

- Python 3.x
- Ollama with LLaMA-3 model installed
- Streamlit
- SQLAlchemy

## 🛠️ Installation

1. Clone the repository
2. Install the required dependencies:
```bash
pip install streamlit ollama sqlalchemy
```
3. Ensure Ollama is installed with the LLaMA-3 model

## 💻 Usage

1. Start the application:
```bash
streamlit run main.py
```

2. Access the web interface through your browser
3. Paste your Python code in the text area
4. Click "Debug & Analyze" to start the process

## 🔄 Workflow

1. **Code Execution**: Your code is run to check for immediate errors
2. **Parser Analysis**: The Parser Agent analyzes your code for issues
3. **Code Fixing**: The Fixer Agent attempts to resolve identified problems
4. **Fixed Code Testing**: The corrected code is executed
5. **Quality Analysis**: The code undergoes quality assessment
6. **History Storage**: The debugging session is saved for future reference

## 📊 Features Breakdown

- **Code Execution Environment**: Secure temporary file-based execution
- **Database Integration**: SQLite backend for session storage
- **Multi-Agent System**: Three specialized AI agents for comprehensive code analysis
- **Interactive UI**: User-friendly Streamlit interface
- **History Tracking**: View past debugging sessions with timestamps

## ⚙️ Configuration

- Default Model: LLaMA-3 (configurable in the `MODEL` constant)
- Execution Timeout: 10 seconds
- History Display: Latest 5 sessions

## 🔒 Security

- Secure code execution in isolated temporary files
- Automatic cleanup of temporary files
- Execution timeout protection



