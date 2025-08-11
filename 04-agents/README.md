# Agents

## Overview

This project demonstrates dynamic decision-making using LangChain agents with custom tools for complex task execution.

## Schema

- **Input:** Complex tasks requiring tool usage
- **LangChain Module:** `initialize_agent`, `Tool`, `ConversationBufferMemory`
- **Agent Type:** `CHAT_CONVERSATIONAL_REACT_DESCRIPTION`
- **Output:** Step-by-step tool usage and final result

## Features

- Conversational agent with memory
- Custom tool integration
- Reasoning visualization
- Multi-step task execution
- Error handling and parsing

## Available Tools

### 1. Calculator

- **Purpose:** Mathematical calculations
- **Example:** "Calculate 15% of 200"

### 2. Text Analyzer

- **Purpose:** Analyze text properties
- **Features:** Word count, character count, sentence estimation
- **Example:** "Analyze this text: 'Hello world'"

### 3. Unit Converter

- **Purpose:** Convert between common units
- **Supported:** Temperature (C↔F), Length (ft↔m)
- **Example:** "Convert 25 celsius to fahrenheit"

### 4. Time Zone

- **Purpose:** Timezone information
- **Supported:** UTC, EST, PST, GMT, CET, JST
- **Example:** "What timezone is EST?"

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
4. Open http://127.0.0.1:7863 in your browser

## Usage

1. Enter a complex task or question
2. Choose whether to show agent reasoning
3. Submit and watch the agent work through the problem
4. View the final result and reasoning process
5. Use "Clear Memory" to reset conversation history

## Example Queries

- "Calculate 15% of 200"
- "Convert 100 fahrenheit to celsius"
- "Convert 6 feet to meters and then multiply by 3"
- "Calculate the area of a circle with radius 5 (use π = 3.14)"

## Code Structure

- `app.py` - Main application with agent and tools
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## Learning Points

- Agent initialization and configuration
- Custom tool creation
- Conversational memory
- ReAct (Reasoning + Acting) pattern
- Tool selection and execution
- Error handling in agent workflows
