# 🔄 Chains

## Overview
This project demonstrates chaining multiple prompts and models using LangChain's `SequentialChain` for multi-step content processing.

## Schema
- **Input:** Original text content
- **LangChain Module:** `SequentialChain`, `LLMChain`
- **Process:** Summarize → Generate Title → Create Hashtags
- **Output:** Multi-step processed results

## Features
- Sequential chain processing
- Step-by-step visualization
- Content summarization
- Title generation
- Hashtag creation
- Example content provided

## Chain Process

### Step 1: Summarization
- Input: Original text
- Output: 2-3 sentence summary

### Step 2: Title Generation
- Input: Summary from Step 1
- Output: Catchy, engaging title

### Step 3: Hashtag Generation
- Input: Summary + Title
- Output: 5-7 relevant hashtags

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

4. Open http://127.0.0.1:7862 in your browser

## Usage
1. Enter or paste text content
2. Choose whether to show step-by-step processing
3. Click "Process with Chains"
4. View the results in separate sections
5. Use "Example Text" for a quick demo

## Code Structure
- `app.py` - Main application with chain setup
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## Learning Points
- SequentialChain usage
- Multi-step processing
- Chain output variables
- Intermediate result handling
- Pipeline design patterns
