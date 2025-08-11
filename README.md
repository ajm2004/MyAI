# LangChain Practice: Micro-Projects with Gemini Integration

This repository contains 9 micro-projects, each focusing on a specific LangChain module with Google Gemini integration and GUI interfaces using Gradio.

## 🌐 Web Navigation Hub

**NEW!** Access all modules through an interactive web interface:

### Quick Start Options:

#### Option 1: Web Hub (Recommended)
```bash
# Start the web server and open in browser
python serve_hub.py
# Opens http://localhost:8000 with full navigation
```

#### Option 2: Master Launcher
```bash
# Interactive command-line menu
python run_hub.py
# Choose modules to run from a menu
```

#### Option 3: Direct Module Access
```bash
# Run individual modules directly
cd 01-llm-base-completion
python app.py
```

## Project Overview

Each project demonstrates a core LangChain concept through:

- ✅ **Basic GUI** (Gradio for fast prototyping)
- ✅ **Gemini Integration** (via ChatGoogleGenerativeAI)
- ✅ **Modular LangChain Features**
- ✅ **Clear Input/Output Schema**
- ✅ **Beginner-Friendly Explanations** (Explained.md in each folder)
- ✅ **Web Navigation** (Easy access to all modules)

## Project Structure

```
LangChainPractice/
├── 01-llm-base-completion/     # Raw Gemini generation with LLMChain
├── 02-prompt-templates/        # Structured, reusable prompts
├── 03-chains/                  # Multi-step prompt chaining
├── 04-agents/                  # Dynamic decision-making with tools
├── 05-tools/                   # Custom and built-in tool usage
├── 06-memory/                  # Conversation with state persistence
├── 07-vector-store-retriever/  # Document embedding and retrieval
├── 08-rag/                     # Retrieval-Augmented Generation
└── 09-full-sandbox/            # Complete agent with tools + memory
```

## Quick Start

1. **Set up environment variables:**

   ```bash
   # Create a .env file in the root directory
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```
2. **Install dependencies for each project:**

   ```bash
   cd 01-llm-base-completion
   pip install -r requirements.txt
   python app.py
   ```
3. **Open the Gradio interface** in your browser (usually http://127.0.0.1:7860)

## Learning Path

### Beginner

- Start with `01-llm-base-completion` - Basic LLM interaction
- Move to `02-prompt-templates` - Learn structured prompting
- Try `06-memory` - Understand conversation state

### Intermediate

- Explore `03-chains` - Multi-step processing
- Experiment with `05-tools` - Tool integration
- Build `07-vector-store-retriever` - Document search

### Advanced

- Master `04-agents` - Dynamic reasoning
- Implement `08-rag` - Knowledge-augmented generation
- Complete `09-full-sandbox` - Full-featured assistant

## 🛠️ Prerequisites

- Python 3.8+
- Google AI Studio API key (for Gemini)
- Basic understanding of Python and AI concepts

## Each Project Contains

- `app.py` - Main application with Gradio GUI
- `requirements.txt` - Python dependencies
- `README.md` - Project-specific documentation
- `config.py` - Configuration and API key management
- `.env.example` - Environment variable template

## Contributing

Feel free to enhance these projects by:

- Adding more LangChain features
- Improving the GUI interfaces
- Adding error handling
- Creating additional examples

## 📄 License

This project is for educational purposes. Please respect API usage limits and terms of service.
