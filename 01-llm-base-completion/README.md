# LLM Base Completion

## Overview

This project demonstrates basic LLM interaction using LangChain's `LLMChain` with Google Gemini.

## Schema

- **Input:** User prompt (text)
- **LangChain Module:** `LLMChain`
- **Gemini Integration:** `ChatGoogleGenerativeAI`
- **Output:** Text completion

## Features

- Simple text input → text output interface
- Basic prompt template
- Error handling
- Example prompts

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```
2. Set up your API key:

   ```bash
   # Create .env file in the project root
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```
3. Run the application:

   ```bash
   python app.py
   ```
4. Open http://127.0.0.1:7860 in your browser

## Usage

1. Enter any prompt in the text box
2. Click "Generate Response" or press Enter
3. View the AI-generated response

## Example Prompts

- "Explain quantum computing in simple terms"
- "Write a short story about a robot learning to paint"
- "What are the benefits of renewable energy?"
- "Create a Python function to calculate fibonacci numbers"

## Code Structure

- `app.py` - Main application with Gradio interface
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## Learning Points

- Basic LangChain setup
- LLMChain usage
- Gemini API integration
- Simple prompt templates
- Gradio interface creation
