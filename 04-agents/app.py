import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import initialize_agent, AgentType, Tool
from langchain.memory import ConversationBufferMemory
import requests
import json
import math

# Load environment variables
load_dotenv()

class AgentsApp:
    def __init__(self):
        self.setup_llm()
        self.setup_tools()
        self.setup_agent()
    
    def setup_llm(self):
        """Initialize the Gemini LLM"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0,
            convert_system_message_to_human=True
        )
    
    def setup_tools(self):
        """Define custom tools for the agent"""
        
        def calculator_tool(expression):
            """Performs basic mathematical calculations"""
            try:
                # Only allow safe mathematical operations
                allowed_chars = set("0123456789+-*/.()")
                if not all(c in allowed_chars or c.isspace() for c in expression):
                    return "Error: Invalid characters in expression"
                
                result = eval(expression)
                return f"Result: {result}"
            except Exception as e:
                return f"Calculation error: {str(e)}"
        
        def text_analyzer_tool(text):
            """Analyzes text properties"""
            try:
                word_count = len(text.split())
                char_count = len(text)
                sentence_count = text.count('.') + text.count('!') + text.count('?')
                
                return f"""Text Analysis:
- Word count: {word_count}
- Character count: {char_count}
- Estimated sentences: {sentence_count}
- Average word length: {char_count/word_count:.1f} characters"""
            except Exception as e:
                return f"Analysis error: {str(e)}"
        
        def unit_converter_tool(conversion_query):
            """Converts between common units"""
            try:
                query = conversion_query.lower()
                
                # Temperature conversions
                if "celsius to fahrenheit" in query or "c to f" in query:
                    # Extract number
                    import re
                    numbers = re.findall(r'-?\d+\.?\d*', query)
                    if numbers:
                        celsius = float(numbers[0])
                        fahrenheit = (celsius * 9/5) + 32
                        return f"{celsius}°C = {fahrenheit}°F"
                
                elif "fahrenheit to celsius" in query or "f to c" in query:
                    import re
                    numbers = re.findall(r'-?\d+\.?\d*', query)
                    if numbers:
                        fahrenheit = float(numbers[0])
                        celsius = (fahrenheit - 32) * 5/9
                        return f"{fahrenheit}°F = {celsius:.1f}°C"
                
                # Length conversions
                elif "feet to meters" in query or "ft to m" in query:
                    import re
                    numbers = re.findall(r'-?\d+\.?\d*', query)
                    if numbers:
                        feet = float(numbers[0])
                        meters = feet * 0.3048
                        return f"{feet} feet = {meters:.2f} meters"
                
                elif "meters to feet" in query or "m to ft" in query:
                    import re
                    numbers = re.findall(r'-?\d+\.?\d*', query)
                    if numbers:
                        meters = float(numbers[0])
                        feet = meters / 0.3048
                        return f"{meters} meters = {feet:.2f} feet"
                
                else:
                    return "Supported conversions: Celsius↔Fahrenheit, Feet↔Meters"
                    
            except Exception as e:
                return f"Conversion error: {str(e)}"
        
        def time_zone_tool(query):
            """Provides basic timezone information"""
            timezones = {
                "utc": "Coordinated Universal Time (UTC+0)",
                "est": "Eastern Standard Time (UTC-5)",
                "pst": "Pacific Standard Time (UTC-8)",
                "gmt": "Greenwich Mean Time (UTC+0)",
                "cet": "Central European Time (UTC+1)",
                "jst": "Japan Standard Time (UTC+9)"
            }
            
            query_lower = query.lower()
            for tz, description in timezones.items():
                if tz in query_lower:
                    return f"{tz.upper()}: {description}"
            
            return f"Available timezones: {', '.join(timezones.keys()).upper()}"
        
        # Create Tool objects
        self.tools = [
            Tool(
                name="Calculator",
                func=calculator_tool,
                description="Performs mathematical calculations. Input should be a mathematical expression like '2+2' or '10*5'"
            ),
            Tool(
                name="TextAnalyzer",
                func=text_analyzer_tool,
                description="Analyzes text properties like word count, character count, etc. Input should be the text to analyze."
            ),
            Tool(
                name="UnitConverter",
                func=unit_converter_tool,
                description="Converts between units. Supports: Celsius to Fahrenheit, Fahrenheit to Celsius, Feet to Meters, Meters to Feet. Example: '25 celsius to fahrenheit'"
            ),
            Tool(
                name="TimeZone",
                func=time_zone_tool,
                description="Provides timezone information. Input timezone abbreviation like 'UTC', 'EST', 'PST', etc."
            )
        ]
    
    def setup_agent(self):
        """Initialize the agent with tools"""
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        self.agent = initialize_agent(
            self.tools,
            self.llm,
            agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
    
    def process_with_agent(self, user_input, show_reasoning):
        """Process user input with the agent"""
        try:
            if not user_input.strip():
                return "Please enter a question or task.", ""
            
            # Run the agent
            response = self.agent.run(input=user_input)
            
            if show_reasoning:
                # Get recent memory for reasoning display
                memory_content = self.memory.chat_memory.messages[-4:] if len(self.memory.chat_memory.messages) > 0 else []
                reasoning = "Agent Reasoning Process:\n"
                for msg in memory_content:
                    if hasattr(msg, 'content'):
                        reasoning += f"- {msg.content[:100]}...\n"
                return response, reasoning
            else:
                return response, ""
        
        except Exception as e:
            return f"Error: {str(e)}", "Error occurred during processing"
    
    def clear_memory(self):
        """Clear the agent's memory"""
        self.memory.clear()
        return "Memory cleared!", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain Agents Demo", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🤖 LangChain Agents")
            gr.Markdown("**Dynamic decision-making using tools and reasoning**")
            
            with gr.Row():
                with gr.Column(scale=2):
                    user_input = gr.Textbox(
                        label="Ask the Agent",
                        placeholder="Try: 'Convert 25 celsius to fahrenheit and then calculate 25 * 2'",
                        lines=3
                    )
                    
                    show_reasoning = gr.Checkbox(
                        label="Show agent reasoning",
                        value=True
                    )
                    
                    submit_btn = gr.Button("Submit Task", variant="primary")
                    clear_memory_btn = gr.Button("Clear Memory", variant="secondary")
                
                with gr.Column(scale=2):
                    agent_response = gr.Textbox(
                        label="Agent Response",
                        lines=8,
                        interactive=False
                    )
                    
                    reasoning_output = gr.Textbox(
                        label="Agent Reasoning",
                        lines=6,
                        interactive=False
                    )
            
            # Available tools
            gr.Markdown("### 🛠️ Available Tools")
            gr.Markdown("""
The agent has access to these tools:

- **Calculator:** Mathematical calculations (e.g., "2+2", "10*5")
- **Text Analyzer:** Analyze text properties (word count, character count)
- **Unit Converter:** Convert between common units (temperature, length)
- **Time Zone:** Get timezone information (UTC, EST, PST, etc.)
            """)
            
            # Example queries
            gr.Markdown("### 💡 Example Queries")
            examples = [
                "Calculate 15% of 200",
                "Convert 100 fahrenheit to celsius",
                "Analyze this text: 'The quick brown fox jumps over the lazy dog'",
                "What timezone is EST?",
                "Convert 6 feet to meters and then multiply by 3",
                "Calculate the area of a circle with radius 5 (use π = 3.14)"
            ]
            
            for example in examples:
                gr.Markdown(f"- {example}")
            
            # Event handlers
            submit_btn.click(
                fn=self.process_with_agent,
                inputs=[user_input, show_reasoning],
                outputs=[agent_response, reasoning_output]
            )
            
            clear_memory_btn.click(
                fn=self.clear_memory,
                outputs=[agent_response, reasoning_output]
            )
            
            user_input.submit(
                fn=self.process_with_agent,
                inputs=[user_input, show_reasoning],
                outputs=[agent_response, reasoning_output]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = AgentsApp()
        interface = app.create_interface()
        
        print("🚀 Starting Agents Demo...")
        print("📝 Schema:")
        print("   Input: Complex tasks requiring tool usage")
        print("   LangChain Module: initialize_agent")
        print("   Tools: Calculator, TextAnalyzer, UnitConverter, TimeZone")
        print("   Output: Step-by-step tool usage and final result")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7863,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
