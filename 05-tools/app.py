import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
import random
import string
import hashlib
import base64

# Load environment variables
load_dotenv()

class ToolsApp:
    def __init__(self):
        self.setup_llm()
        self.setup_tools()
    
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
        """Define various utility tools"""
        
        def password_generator(length_str="12"):
            """Generate a secure password"""
            try:
                length = int(length_str)
                if length < 4 or length > 50:
                    return "Password length must be between 4 and 50 characters"
                
                chars = string.ascii_letters + string.digits + "!@#$%^&*"
                password = ''.join(random.choice(chars) for _ in range(length))
                return f"Generated password: {password}"
            except ValueError:
                return "Please provide a valid number for password length"
        
        def text_encoder(text_and_method):
            """Encode text using various methods"""
            try:
                if " base64" in text_and_method.lower():
                    text = text_and_method.replace(" base64", "").replace(" BASE64", "")
                    encoded = base64.b64encode(text.encode()).decode()
                    return f"Base64 encoded: {encoded}"
                
                elif " hash" in text_and_method.lower() or " md5" in text_and_method.lower():
                    text = text_and_method.replace(" hash", "").replace(" md5", "").replace(" MD5", "")
                    hashed = hashlib.md5(text.encode()).hexdigest()
                    return f"MD5 hash: {hashed}"
                
                elif " sha256" in text_and_method.lower():
                    text = text_and_method.replace(" sha256", "").replace(" SHA256", "")
                    hashed = hashlib.sha256(text.encode()).hexdigest()
                    return f"SHA256 hash: {hashed}"
                
                else:
                    return "Supported methods: base64, md5, sha256. Example: 'hello world base64'"
            except Exception as e:
                return f"Encoding error: {str(e)}"
        
        def uuid_generator(version="4"):
            """Generate UUID"""
            import uuid
            try:
                if version == "4":
                    return f"UUID4: {str(uuid.uuid4())}"
                elif version == "1":
                    return f"UUID1: {str(uuid.uuid1())}"
                else:
                    return "Supported versions: 1, 4"
            except Exception as e:
                return f"UUID generation error: {str(e)}"
        
        def word_counter(text):
            """Count words, characters, and lines in text"""
            try:
                lines = text.split('\n')
                words = text.split()
                chars = len(text)
                chars_no_spaces = len(text.replace(' ', ''))
                
                return f"""Text Statistics:
- Lines: {len(lines)}
- Words: {len(words)}
- Characters (with spaces): {chars}
- Characters (without spaces): {chars_no_spaces}
- Average word length: {chars_no_spaces/len(words):.1f}"""
            except Exception as e:
                return f"Analysis error: {str(e)}"
        
        def json_formatter(json_text):
            """Format and validate JSON"""
            import json
            try:
                parsed = json.loads(json_text)
                formatted = json.dumps(parsed, indent=2)
                return f"Formatted JSON:\n{formatted}"
            except json.JSONDecodeError as e:
                return f"Invalid JSON: {str(e)}"
            except Exception as e:
                return f"Formatting error: {str(e)}"
        
        def color_converter(color_input):
            """Convert between color formats"""
            try:
                color = color_input.lower().strip()
                
                # Hex to RGB
                if color.startswith('#') and len(color) == 7:
                    hex_color = color[1:]
                    r = int(hex_color[0:2], 16)
                    g = int(hex_color[2:4], 16)
                    b = int(hex_color[4:6], 16)
                    return f"HEX {color} = RGB({r}, {g}, {b})"
                
                # RGB to Hex (format: "rgb(255,0,0)" or "255,0,0")
                elif "rgb" in color or "," in color:
                    import re
                    numbers = re.findall(r'\d+', color)
                    if len(numbers) >= 3:
                        r, g, b = int(numbers[0]), int(numbers[1]), int(numbers[2])
                        if all(0 <= val <= 255 for val in [r, g, b]):
                            hex_color = f"#{r:02x}{g:02x}{b:02x}"
                            return f"RGB({r}, {g}, {b}) = HEX {hex_color}"
                
                return "Supported formats: #RRGGBB, RGB(r,g,b), or r,g,b"
            except Exception as e:
                return f"Color conversion error: {str(e)}"
        
        # Create Tool objects
        self.tools = [
            Tool(
                name="PasswordGenerator",
                func=password_generator,
                description="Generate secure passwords. Input: password length (4-50). Example: '12'"
            ),
            Tool(
                name="TextEncoder",
                func=text_encoder,
                description="Encode text using base64, MD5, or SHA256. Format: 'text method'. Example: 'hello world base64'"
            ),
            Tool(
                name="UUIDGenerator",
                func=uuid_generator,
                description="Generate UUID. Input: version (1 or 4). Example: '4'"
            ),
            Tool(
                name="WordCounter",
                func=word_counter,
                description="Count words, characters, and lines in text. Input: the text to analyze."
            ),
            Tool(
                name="JSONFormatter",
                func=json_formatter,
                description="Format and validate JSON. Input: JSON string to format."
            ),
            Tool(
                name="ColorConverter",
                func=color_converter,
                description="Convert between color formats (HEX ↔ RGB). Examples: '#FF0000', 'RGB(255,0,0)', '255,0,0'"
            )
        ]
    
    def use_tool_directly(self, tool_name, tool_input):
        """Use a specific tool directly"""
        try:
            for tool in self.tools:
                if tool.name.lower() == tool_name.lower():
                    result = tool.run(tool_input)
                    return f"Tool: {tool.name}\nInput: {tool_input}\nResult: {result}"
            
            return f"Tool '{tool_name}' not found. Available tools: {', '.join([t.name for t in self.tools])}"
        
        except Exception as e:
            return f"Error using tool: {str(e)}"
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain Tools Demo", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🛠️ LangChain Tools")
            gr.Markdown("**Custom and built-in tool invocation for utility functions**")
            
            with gr.Row():
                with gr.Column(scale=1):
                    tool_dropdown = gr.Dropdown(
                        choices=[tool.name for tool in self.tools],
                        label="Select Tool",
                        value="PasswordGenerator"
                    )
                    
                    tool_input = gr.Textbox(
                        label="Tool Input",
                        placeholder="Enter input for the selected tool...",
                        lines=3
                    )
                    
                    use_tool_btn = gr.Button("Use Tool", variant="primary")
                    clear_btn = gr.Button("Clear", variant="secondary")
                
                with gr.Column(scale=2):
                    tool_output = gr.Textbox(
                        label="Tool Output",
                        lines=10,
                        interactive=False
                    )
            
            # Tool descriptions
            gr.Markdown("### 🔧 Available Tools")
            
            tool_descriptions = {
                "PasswordGenerator": "Generate secure passwords with specified length (4-50 characters)",
                "TextEncoder": "Encode text using Base64, MD5, or SHA256 hashing",
                "UUIDGenerator": "Generate unique identifiers (UUID1 or UUID4)",
                "WordCounter": "Analyze text statistics (words, characters, lines)",
                "JSONFormatter": "Format and validate JSON strings",
                "ColorConverter": "Convert between HEX and RGB color formats"
            }
            
            for tool_name, description in tool_descriptions.items():
                gr.Markdown(f"- **{tool_name}:** {description}")
            
            # Examples for each tool
            gr.Markdown("### 💡 Example Inputs")
            examples = {
                "PasswordGenerator": "12",
                "TextEncoder": "hello world base64",
                "UUIDGenerator": "4",
                "WordCounter": "The quick brown fox jumps over the lazy dog",
                "JSONFormatter": '{"name": "John", "age": 30}',
                "ColorConverter": "#FF0000"
            }
            
            def update_placeholder(tool_name):
                if tool_name in examples:
                    return gr.update(placeholder=f"Example: {examples[tool_name]}")
                return gr.update(placeholder="Enter input for the selected tool...")
            
            # Event handlers
            tool_dropdown.change(
                fn=update_placeholder,
                inputs=[tool_dropdown],
                outputs=[tool_input]
            )
            
            use_tool_btn.click(
                fn=self.use_tool_directly,
                inputs=[tool_dropdown, tool_input],
                outputs=[tool_output]
            )
            
            clear_btn.click(
                fn=lambda: ("", ""),
                outputs=[tool_input, tool_output]
            )
            
            tool_input.submit(
                fn=self.use_tool_directly,
                inputs=[tool_dropdown, tool_input],
                outputs=[tool_output]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = ToolsApp()
        interface = app.create_interface()
        
        print("🚀 Starting Tools Demo...")
        print("📝 Schema:")
        print("   Input: Tool name + input data")
        print("   LangChain Module: Tool class")
        print("   Output: Tool execution result")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7864,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
