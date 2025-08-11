# Prompt Templates

## Overview

This project demonstrates structured, reusable prompts using LangChain's `PromptTemplate` class with variable substitution.

## Schema

- **Input:** Template variables (product_name, audience, key_features, etc.)
- **LangChain Module:** `PromptTemplate`
- **Gemini Integration:** `ChatGoogleGenerativeAI`
- **Output:** Formatted template + LLM completion

## Features

- 4 different prompt templates
- Dynamic input fields based on selected template
- Variable substitution preview
- Professional content generation

## Available Templates

### 1. Product Marketing

Generate marketing copy with:

- Product name
- Target audience
- Key features
- Tone

### 2. Code Explanation

Explain code snippets with:

- Programming language
- Experience level
- Code to explain

### 3. Email Generator

Create professional emails with:

- Recipient
- Subject
- Purpose
- Tone
- Key points

### 4. Story Creator

Write creative stories with:

- Genre
- Main character
- Setting
- Plot element
- Word count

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
4. Open http://127.0.0.1:7861 in your browser

## Usage

1. Select a template from the dropdown
2. Fill in the dynamic input fields
3. Click "Generate Content"
4. View the formatted prompt and AI response

## Code Structure

- `app.py` - Main application with template management
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## Learning Points

- PromptTemplate class usage
- Variable substitution in prompts
- Dynamic UI generation
- Template reusability
- Structured prompt engineering
