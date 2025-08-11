import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.agents import initialize_agent, AgentType, Tool
from langchain.memory import ConversationBufferMemory
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.schema import Document
import json
import datetime
import random
import string

# Load environment variables
load_dotenv()

class FullSandboxApp:
    def __init__(self):
        self.setup_llm()
        self.setup_embeddings()
        self.setup_memory()
        self.setup_tools()
        self.setup_agent()
        self.vector_store = None
        self.conversation_history = []
    
    def setup_llm(self):
        """Initialize the Gemini LLM"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.7,
            convert_system_message_to_human=True
        )
    
    def setup_embeddings(self):
        """Initialize Google embeddings"""
        api_key = os.getenv("GOOGLE_API_KEY")
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )
    
    def setup_memory(self):
        """Setup conversation memory"""
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
    
    def setup_tools(self):
        """Setup all available tools"""
        
        def calculator_tool(expression):
            """Advanced calculator with math functions"""
            try:
                import math
                # Add math functions to the namespace
                safe_dict = {
                    "__builtins__": {},
                    "abs": abs, "round": round, "min": min, "max": max,
                    "sum": sum, "pow": pow,
                    "sin": math.sin, "cos": math.cos, "tan": math.tan,
                    "sqrt": math.sqrt, "log": math.log, "exp": math.exp,
                    "pi": math.pi, "e": math.e
                }
                result = eval(expression, safe_dict)
                return f"Result: {result}"
            except Exception as e:
                return f"Calculation error: {str(e)}"
        
        def knowledge_search_tool(query):
            """Search loaded knowledge base"""
            try:
                if not self.vector_store:
                    return "No knowledge base loaded. Use the knowledge management tool first."
                
                docs = self.vector_store.similarity_search(query, k=2)
                if not docs:
                    return "No relevant information found in knowledge base."
                
                results = []
                for i, doc in enumerate(docs, 1):
                    content = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                    results.append(f"Result {i}: {content}")
                
                return "\n\n".join(results)
            except Exception as e:
                return f"Search error: {str(e)}"
        
        def knowledge_management_tool(action_and_content):
            """Manage knowledge base - format: 'action: content'"""
            try:
                if ":" not in action_and_content:
                    return "Format: 'add: your content' or 'clear'"
                
                action, content = action_and_content.split(":", 1)
                action = action.strip().lower()
                content = content.strip()
                
                if action == "add":
                    # Add to knowledge base
                    doc = Document(page_content=content)
                    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
                    chunks = text_splitter.split_documents([doc])
                    
                    if self.vector_store:
                        # Add to existing vector store
                        self.vector_store.add_documents(chunks)
                    else:
                        # Create new vector store
                        self.vector_store = FAISS.from_documents(chunks, self.embeddings)
                    
                    return f"Added {len(chunks)} chunks to knowledge base."
                
                elif action == "clear":
                    self.vector_store = None
                    return "Knowledge base cleared."
                
                else:
                    return "Available actions: 'add: content' or 'clear'"
                    
            except Exception as e:
                return f"Knowledge management error: {str(e)}"
        
        def datetime_tool(request):
            """Get current date/time or perform date calculations"""
            try:
                now = datetime.datetime.now()
                request = request.lower()
                
                if "date" in request and "time" in request:
                    return f"Current date and time: {now.strftime('%Y-%m-%d %H:%M:%S')}"
                elif "date" in request:
                    return f"Current date: {now.strftime('%Y-%m-%d')}"
                elif "time" in request:
                    return f"Current time: {now.strftime('%H:%M:%S')}"
                elif "day" in request:
                    return f"Today is {now.strftime('%A')}"
                else:
                    return f"Current date and time: {now.strftime('%Y-%m-%d %H:%M:%S')}"
                    
            except Exception as e:
                return f"DateTime error: {str(e)}"
        
        def text_generator_tool(specification):
            """Generate various types of text content"""
            try:
                spec = specification.lower()
                
                if "password" in spec:
                    length = 12
                    if "length" in spec:
                        import re
                        numbers = re.findall(r'\d+', spec)
                        if numbers:
                            length = min(int(numbers[0]), 50)
                    
                    chars = string.ascii_letters + string.digits + "!@#$%^&*"
                    password = ''.join(random.choice(chars) for _ in range(length))
                    return f"Generated password: {password}"
                
                elif "uuid" in spec:
                    import uuid
                    return f"Generated UUID: {str(uuid.uuid4())}"
                
                elif "lorem" in spec or "placeholder" in spec:
                    return "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua."
                
                else:
                    return "Available generators: password, uuid, lorem/placeholder text"
                    
            except Exception as e:
                return f"Text generation error: {str(e)}"
        
        def data_formatter_tool(data_and_format):
            """Format data in various ways - format: 'data | format'"""
            try:
                if "|" not in data_and_format:
                    return "Format: 'your data | json' or 'your data | table'"
                
                data, format_type = data_and_format.split("|", 1)
                data = data.strip()
                format_type = format_type.strip().lower()
                
                if format_type == "json":
                    try:
                        # Try to parse and format as JSON
                        parsed = json.loads(data)
                        formatted = json.dumps(parsed, indent=2)
                        return f"Formatted JSON:\n{formatted}"
                    except:
                        return "Invalid JSON data provided"
                
                elif format_type == "table":
                    # Simple table formatting for comma-separated data
                    lines = data.split('\n')
                    if len(lines) > 1:
                        formatted = []
                        for line in lines:
                            formatted.append(f"| {' | '.join(line.split(','))} |")
                        return "Table format:\n" + "\n".join(formatted)
                    else:
                        return "Table format requires multiple lines of comma-separated data"
                
                else:
                    return "Available formats: json, table"
                    
            except Exception as e:
                return f"Formatting error: {str(e)}"
        
        # Create Tool objects
        self.tools = [
            Tool(
                name="Calculator",
                func=calculator_tool,
                description="Advanced calculator supporting basic math and functions like sin, cos, sqrt, log. Example: '2+2' or 'sqrt(16)'"
            ),
            Tool(
                name="KnowledgeSearch",
                func=knowledge_search_tool,
                description="Search the loaded knowledge base for information. Input: search query"
            ),
            Tool(
                name="KnowledgeManager",
                func=knowledge_management_tool,
                description="Manage knowledge base. Format: 'add: content' to add info or 'clear' to clear all"
            ),
            Tool(
                name="DateTime",
                func=datetime_tool,
                description="Get current date/time information. Input: 'date', 'time', 'datetime', or 'day'"
            ),
            Tool(
                name="TextGenerator",
                func=text_generator_tool,
                description="Generate text content. Options: 'password', 'uuid', 'lorem text'"
            ),
            Tool(
                name="DataFormatter",
                func=data_formatter_tool,
                description="Format data. Format: 'data | format_type'. Supported: json, table"
            )
        ]
    
    def setup_agent(self):
        """Initialize the full-featured agent"""
        self.agent = initialize_agent(
            self.tools,
            self.llm,
            agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5
        )
    
    def chat_with_agent(self, user_input, show_reasoning):
        """Chat with the full-featured agent"""
        try:
            if not user_input.strip():
                return "Please enter a message or task.", "", ""
            
            # Store user input
            self.conversation_history.append({"role": "user", "content": user_input})
            
            # Get agent response
            response = self.agent.run(input=user_input)
            
            # Store agent response
            self.conversation_history.append({"role": "assistant", "content": response})
            
            # Format conversation history
            history = []
            for msg in self.conversation_history[-10:]:  # Show last 10 messages
                role = "🧑 You" if msg["role"] == "user" else "🤖 Agent"
                history.append(f"{role}: {msg['content']}")
            
            conversation_text = "\n\n".join(history)
            
            # Get reasoning if requested
            reasoning = ""
            if show_reasoning:
                memory_msgs = self.memory.chat_memory.messages[-4:] if self.memory.chat_memory.messages else []
                reasoning_parts = []
                for msg in memory_msgs:
                    if hasattr(msg, 'content'):
                        content = msg.content[:150] + "..." if len(msg.content) > 150 else msg.content
                        reasoning_parts.append(f"- {content}")
                reasoning = "\n".join(reasoning_parts) if reasoning_parts else "No reasoning available"
            
            return response, conversation_text, reasoning
        
        except Exception as e:
            return f"Error: {str(e)}", "", ""
    
    def clear_conversation(self):
        """Clear conversation history and memory"""
        self.memory.clear()
        self.conversation_history = []
        return "Conversation cleared!", "", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="Full LangChain Sandbox", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🧪 Full LangChain Sandbox")
            gr.Markdown("**Complete agent with tools, memory, and knowledge management**")
            
            with gr.Row():
                with gr.Column(scale=2):
                    user_input = gr.Textbox(
                        label="Your Message/Task",
                        placeholder="Ask me anything or give me a complex task to solve...",
                        lines=4
                    )
                    
                    with gr.Row():
                        send_btn = gr.Button("Send Message", variant="primary")
                        clear_btn = gr.Button("Clear Conversation", variant="secondary")
                    
                    show_reasoning = gr.Checkbox(
                        label="Show agent reasoning",
                        value=True
                    )
                    
                    agent_response = gr.Textbox(
                        label="Agent Response",
                        lines=8,
                        interactive=False
                    )
                
                with gr.Column(scale=2):
                    conversation_history = gr.Textbox(
                        label="Conversation History",
                        lines=8,
                        interactive=False
                    )
                    
                    agent_reasoning = gr.Textbox(
                        label="Agent Reasoning Process",
                        lines=6,
                        interactive=False
                    )
            
            # Available capabilities
            gr.Markdown("### 🛠️ Agent Capabilities")
            gr.Markdown("""
This full-featured agent combines all LangChain concepts and can:

**🧮 Calculate & Compute**
- Perform advanced math calculations
- Use trigonometric and logarithmic functions

**🧠 Knowledge Management**  
- Add information to a personal knowledge base
- Search through stored knowledge
- Build up context over time

**📅 Date & Time**
- Get current date and time
- Perform date-related queries

**✨ Text Generation**
- Generate secure passwords
- Create UUIDs
- Generate placeholder text

**📊 Data Processing**
- Format JSON data
- Create simple tables from CSV data

**💭 Memory & Context**
- Remember conversation history
- Reference previous discussions
- Maintain context across interactions
            """)
            
            # Example tasks
            gr.Markdown("### 💡 Example Complex Tasks")
            examples = [
                "Add this to my knowledge base: 'Python is great for data science'. Then search for information about Python.",
                "Calculate the area of a circle with radius 5, then generate a UUID for the result.",
                "What's the current time? Also generate a 16-character password.",
                "Add information about your favorite programming language to the knowledge base, then ask me about it.",
                "Format this JSON: {'name': 'John', 'age': 30} and tell me what today's date is.",
                "Calculate sqrt(144) + sin(pi/2), then search the knowledge base for any math-related information."
            ]
            
            for example in examples:
                gr.Markdown(f"- {example}")
            
            # Event handlers
            send_btn.click(
                fn=self.chat_with_agent,
                inputs=[user_input, show_reasoning],
                outputs=[agent_response, conversation_history, agent_reasoning]
            )
            
            clear_btn.click(
                fn=self.clear_conversation,
                outputs=[agent_response, conversation_history, agent_reasoning]
            )
            
            user_input.submit(
                fn=self.chat_with_agent,
                inputs=[user_input, show_reasoning],
                outputs=[agent_response, conversation_history, agent_reasoning]
            )
            
            # Clear input after sending
            send_btn.click(
                fn=lambda: "",
                outputs=[user_input]
            )
            
            user_input.submit(
                fn=lambda: "",
                outputs=[user_input]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = FullSandboxApp()
        interface = app.create_interface()
        
        print("🚀 Starting Full LangChain Sandbox...")
        print("📝 Schema:")
        print("   Input: Open-ended tasks and questions")
        print("   LangChain Modules: Agents + Tools + Memory + Vector Store")
        print("   Output: Complete assistant with reasoning and context")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7868,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
