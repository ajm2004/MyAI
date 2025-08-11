# Memory

## Overview

Conversation with state persistence using different LangChain memory types.

## Memory Types

- **Buffer:** Stores all conversation history
- **Buffer Window:** Keeps last N exchanges
- **Summary:** Summarizes old conversations
- **Summary Buffer:** Recent messages + summarized history

## Setup

1. `pip install -r requirements.txt`
2. Set GOOGLE_API_KEY in .env
3. `python app.py`
4. Open http://127.0.0.1:7865
