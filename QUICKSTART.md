# Quick Start Guide

## 🌐 Easiest Way: Web Hub

### Start the Interactive Web Interface

**Windows (Double-click):**
- Double-click `start_hub.bat` or run `start_hub.ps1`

**Any Platform:**
```bash
python serve_hub.py
```
This opens a beautiful web interface at `http://localhost:8000` where you can:
- 📋 Browse all modules with descriptions
- 🚀 Launch any module with one click  
- 📚 Read explanations and documentation
- 🧭 Navigate between modules easily

## 📋 Alternative: Command Menu

```bash
python run_hub.py
```
Interactive command-line menu to select and run modules.

## Prerequisites

- Python 3.8+ installed
- Google AI Studio API key ([Get one here](https://makersuite.google.com/app/apikey))

## One-Click Setup (Windows)

### Option 1: PowerShell Script

```powershell
# Open PowerShell in the project directory and run:
.\setup.ps1
```

### Option 2: Python Script

```bash
python setup.py
```

## Manual Setup

### 1. Environment Setup

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your API key:
GOOGLE_API_KEY=your_actual_api_key_here
```

### 2. Install Dependencies for All Projects

```bash
# Install dependencies for each project
cd 01-llm-base-completion && pip install -r requirements.txt && cd ..
cd 02-prompt-templates && pip install -r requirements.txt && cd ..
cd 03-chains && pip install -r requirements.txt && cd ..
cd 04-agents && pip install -r requirements.txt && cd ..
cd 05-tools && pip install -r requirements.txt && cd ..
cd 06-memory && pip install -r requirements.txt && cd ..
cd 07-vector-store-retriever && pip install -r requirements.txt && cd ..
cd 08-rag && pip install -r requirements.txt && cd ..
cd 09-full-sandbox && pip install -r requirements.txt && cd ..
```

### 3. Run Any Project

```bash
# Navigate to a project directory
cd 01-llm-base-completion

# Run the application
python app.py

# Open http://127.0.0.1:7860 in your browser
```

## Project Ports

- **01-llm-base-completion**: http://127.0.0.1:7860
- **02-prompt-templates**: http://127.0.0.1:7861
- **03-chains**: http://127.0.0.1:7862
- **04-agents**: http://127.0.0.1:7863
- **05-tools**: http://127.0.0.1:7864
- **06-memory**: http://127.0.0.1:7865
- **07-vector-store-retriever**: http://127.0.0.1:7866
- **08-rag**: http://127.0.0.1:7867
- **09-full-sandbox**: http://127.0.0.1:7868

## Learning Path

### Beginner (Start Here)

1. **01-llm-base-completion** - Basic LLM interaction
2. **02-prompt-templates** - Structured prompting
3. **06-memory** - Conversation with state

### Intermediate

4. **03-chains** - Multi-step processing
5. **05-tools** - Tool integration
6. **07-vector-store-retriever** - Document search

### Advanced

7. **04-agents** - Dynamic reasoning
8. **08-rag** - Knowledge-augmented generation
9. **09-full-sandbox** - Complete assistant

## Troubleshooting

### Common Issues

**"Import gradio could not be resolved"**

- Install dependencies: `pip install -r requirements.txt`

**"GOOGLE_API_KEY not found"**

- Create `.env` file with your API key
- Restart the application

**"Port already in use"**

- Close other applications using the same port
- Or modify the port number in the app.py file

**"Permission denied" on Windows**

- Run PowerShell as Administrator for the setup script

### Getting Help

1. Check the README.md in each project directory
2. Verify your API key is valid
3. Ensure all dependencies are installed
4. Check Python version (3.8+ required)

## Next Steps

- Customize the projects for your specific needs
- Add more tools and chains
- Integrate with other LangChain features
- Build your own AI applications!
