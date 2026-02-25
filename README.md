# AI Web Dev Agent 🚀

**AI Web Dev Agent** is an autonomous coding partner designed to help you build, debug, and manage web applications efficiently. Powered by the Google Gemini API, it provides a seamless developer experience with a modern GUI and a robust execution engine.

## ✨ Features

- **Autonomous Code Generation**: Generate production-ready code from natural language prompts.
- **Multi-file Editing**: Edit and manage several files simultaneously to maintain project coherence.
- **Self-Correction & Debugging Loop**: Automatically identifies and fixes errors through an iterative reasoning loop.
- **Terminal Execution Interface**: Runs commands and scripts directly within the development environment.
- **Planning & Reasoning Engine**: Leverages the power of Google Gemini to architect solutions before implementation.
- **Modern GUI**: A sleek, user-friendly interface built with `CustomTkinter`.

## 🛠️ Tech Stack

- **Reasoning**: [Google Gemini API](https://ai.google.dev/)
- **Frontend**: [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)
- **Environment Management**: Python-dotenv
- **Terminal UI**: Rich
- **File Monitoring**: Watchdog

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- A Google Gemini API Key

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/dhr9v/ai-webdev-coder.git
   cd ai-webdev-coder
   ```

2. **Set up a virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r ai_dev_agent/requirements.txt
   ```

### Configuration

Create a `.env` file in the `ai_dev_agent` directory and add your API key:

```env
GEMINI_API_KEY=your_gen_ai_api_key_here
```

## 🖥️ Usage

To launch the AI Web Dev Agent, run the following command:

```bash
python ai_dev_agent/main.py
```

Once the GUI opens, you can start describing your project or the changes you want to make, and the agent will handle the rest.

## 📂 Project Structure

```text
ai_dev_agent/
├── agent/            # Core agent logic (Planner, Editor, Executor, Debugger)
├── core/             # Infrastructure (Gemini Client, File Manager, Memory, Terminal)
├── ui/              # User interface components
└── main.py          # Application entry point
```

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests to improve the agent's capabilities.

## 📄 License

[MIT License](LICENSE)
