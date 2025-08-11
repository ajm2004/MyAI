import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import ConversationChain
from langchain.memory import (
    ConversationBufferMemory,
    ConversationBufferWindowMemory,
    ConversationSummaryMemory,
    ConversationSummaryBufferMemory
)

# Load environment variables
load_dotenv()

class MemoryApp:
    def __init__(self):
        self.setup_llm()
        self.setup_memory_types()
        self.current_chain = None
        self.current_memory_type = "Buffer"
    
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
    
    def setup_memory_types(self):
        """Setup different memory types"""
        self.memory_types = {
            "Buffer": ConversationBufferMemory(return_messages=True),
            "Buffer Window (3)": ConversationBufferWindowMemory(k=3, return_messages=True),
            "Summary": ConversationSummaryMemory(llm=self.llm, return_messages=True),
            "Summary Buffer": ConversationSummaryBufferMemory(llm=self.llm, max_token_limit=100, return_messages=True)
        }
        
        # Initialize with buffer memory
        self.switch_memory_type("Buffer")
    
    def switch_memory_type(self, memory_type):
        """Switch to a different memory type"""
        if memory_type in self.memory_types:
            self.current_memory_type = memory_type
            self.current_chain = ConversationChain(
                llm=self.llm,
                memory=self.memory_types[memory_type],
                verbose=True
            )
            return f"Switched to {memory_type} memory. Memory cleared."
        return f"Unknown memory type: {memory_type}"
    
    def chat_with_memory(self, user_input, memory_type):
        """Chat with the selected memory type"""
        try:
            if not user_input.strip():
                return "Please enter a message.", "", ""
            
            # Switch memory type if changed
            if memory_type != self.current_memory_type:
                self.switch_memory_type(memory_type)
            
            # Get response from conversation chain
            response = self.current_chain.predict(input=user_input)
            
            # Get memory contents
            memory_content = self.get_memory_content(memory_type)
            
            # Get memory stats
            memory_stats = self.get_memory_stats(memory_type)
            
            return response, memory_content, memory_stats
        
        except Exception as e:
            return f"Error: {str(e)}", "", ""
    
    def get_memory_content(self, memory_type):
        """Get the current memory content"""
        try:
            memory = self.memory_types[memory_type]
            
            if hasattr(memory, 'chat_memory') and hasattr(memory.chat_memory, 'messages'):
                messages = memory.chat_memory.messages
                if not messages:
                    return "No conversation history yet."
                
                content = []
                for msg in messages:
                    if hasattr(msg, 'content'):
                        role = "Human" if "human" in str(type(msg)).lower() else "AI"
                        content.append(f"{role}: {msg.content}")
                
                return "\n\n".join(content[-10:])  # Show last 10 messages
            
            return "Memory content not available for this memory type."
        
        except Exception as e:
            return f"Error retrieving memory: {str(e)}"
    
    def get_memory_stats(self, memory_type):
        """Get memory statistics"""
        try:
            memory = self.memory_types[memory_type]
            stats = [f"Memory Type: {memory_type}"]
            
            if hasattr(memory, 'chat_memory') and hasattr(memory.chat_memory, 'messages'):
                message_count = len(memory.chat_memory.messages)
                stats.append(f"Total Messages: {message_count}")
                
                if memory_type == "Buffer Window (3)":
                    stats.append(f"Window Size: 3 (keeps last 3 exchanges)")
                elif memory_type == "Summary":
                    stats.append("Summarizes old conversations")
                elif memory_type == "Summary Buffer":
                    stats.append("Combines summary + recent buffer")
            
            return "\n".join(stats)
        
        except Exception as e:
            return f"Error getting stats: {str(e)}"
    
    def clear_memory(self, memory_type):
        """Clear the selected memory"""
        try:
            if memory_type in self.memory_types:
                self.memory_types[memory_type].clear()
                if memory_type == self.current_memory_type:
                    self.switch_memory_type(memory_type)
                return "Memory cleared!", "Memory cleared.", f"Memory Type: {memory_type}\nTotal Messages: 0"
            return "Invalid memory type", "", ""
        except Exception as e:
            return f"Error clearing memory: {str(e)}", "", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain Memory Demo", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🧠 LangChain Memory")
            gr.Markdown("**Conversation with state persistence using different memory types**")
            
            with gr.Row():
                with gr.Column(scale=2):
                    memory_dropdown = gr.Dropdown(
                        choices=list(self.memory_types.keys()),
                        label="Memory Type",
                        value="Buffer"
                    )
                    
                    user_input = gr.Textbox(
                        label="Your Message",
                        placeholder="Start a conversation...",
                        lines=3
                    )
                    
                    with gr.Row():
                        send_btn = gr.Button("Send Message", variant="primary")
                        clear_btn = gr.Button("Clear Memory", variant="secondary")
                    
                    ai_response = gr.Textbox(
                        label="AI Response",
                        lines=5,
                        interactive=False
                    )
                
                with gr.Column(scale=2):
                    memory_content = gr.Textbox(
                        label="Memory Content",
                        lines=8,
                        interactive=False
                    )
                    
                    memory_stats = gr.Textbox(
                        label="Memory Statistics",
                        lines=4,
                        interactive=False
                    )
            
            # Memory type explanations
            gr.Markdown("### 🧠 Memory Types Explained")
            memory_explanations = {
                "Buffer": "Stores all conversation history in memory",
                "Buffer Window (3)": "Keeps only the last 3 message exchanges",
                "Summary": "Summarizes old conversations to save space",
                "Summary Buffer": "Combines recent messages with summarized history"
            }
            
            for mem_type, explanation in memory_explanations.items():
                gr.Markdown(f"- **{mem_type}:** {explanation}")
            
            # Example conversation starters
            gr.Markdown("### 💭 Try These Conversation Topics")
            examples = [
                "Hi! My name is Alice and I'm a software developer.",
                "What's my name and profession?",
                "I have a cat named Whiskers who loves to play.",
                "Tell me about my pet.",
                "I'm planning a trip to Japan next month.",
                "What are my travel plans?"
            ]
            
            for example in examples:
                gr.Markdown(f"- {example}")
            
            # Event handlers
            send_btn.click(
                fn=self.chat_with_memory,
                inputs=[user_input, memory_dropdown],
                outputs=[ai_response, memory_content, memory_stats]
            )
            
            clear_btn.click(
                fn=self.clear_memory,
                inputs=[memory_dropdown],
                outputs=[ai_response, memory_content, memory_stats]
            )
            
            user_input.submit(
                fn=self.chat_with_memory,
                inputs=[user_input, memory_dropdown],
                outputs=[ai_response, memory_content, memory_stats]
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
        app = MemoryApp()
        interface = app.create_interface()
        
        print("🚀 Starting Memory Demo...")
        print("📝 Schema:")
        print("   Input: Chat messages")
        print("   LangChain Module: ConversationChain with Memory")
        print("   Memory Types: Buffer, Window, Summary, Summary Buffer")
        print("   Output: Responses with memory-aware behavior")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7865,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
