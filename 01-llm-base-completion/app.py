import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

# Load environment variables
load_dotenv()

class LLMCompletionApp:
    def __init__(self):
        self.setup_llm()
    
    def setup_llm(self):
        """Initialize the Gemini LLM with LangChain"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.7,
            convert_system_message_to_human=True
        )
        
        # Create a simple prompt template
        prompt = PromptTemplate(
            input_variables=["user_input"],
            template="Human: {user_input}\n\nAssistant: "
        )
        
        # Create LLM chain
        self.chain = LLMChain(
            llm=self.llm,
            prompt=prompt,
            verbose=True
        )
    
    def generate_response(self, user_prompt):
        """Generate response using LLMChain"""
        try:
            if not user_prompt.strip():
                return "Please enter a prompt."
            
            response = self.chain.run(user_input=user_prompt)
            return response
        
        except Exception as e:
            return f"Error: {str(e)}"
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain LLM Base Completion", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🤖 LangChain LLM Base Completion")
            gr.Markdown("**Test raw Gemini generation with LangChain's LLMChain**")
            
            with gr.Row():
                with gr.Column(scale=2):
                    prompt_input = gr.Textbox(
                        label="Enter your prompt",
                        placeholder="Ask me anything...",
                        lines=3
                    )
                    
                    submit_btn = gr.Button("Generate Response", variant="primary")
                    clear_btn = gr.Button("Clear", variant="secondary")
                
                with gr.Column(scale=3):
                    output_text = gr.Textbox(
                        label="Generated Response",
                        lines=10,
                        interactive=False
                    )
            
            # Examples
            gr.Markdown("### 💡 Example Prompts")
            examples = [
                "Explain quantum computing in simple terms",
                "Write a short story about a robot learning to paint",
                "What are the benefits of renewable energy?",
                "Create a Python function to calculate fibonacci numbers"
            ]
            
            for example in examples:
                gr.Markdown(f"- {example}")
            
            # Event handlers
            submit_btn.click(
                fn=self.generate_response,
                inputs=[prompt_input],
                outputs=[output_text]
            )
            
            clear_btn.click(
                fn=lambda: ("", ""),
                outputs=[prompt_input, output_text]
            )
            
            # Allow Enter key to submit
            prompt_input.submit(
                fn=self.generate_response,
                inputs=[prompt_input],
                outputs=[output_text]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = LLMCompletionApp()
        interface = app.create_interface()
        
        print("🚀 Starting LLM Base Completion Demo...")
        print("📝 Schema:")
        print("   Input: User prompt")
        print("   LangChain Module: LLMChain")
        print("   Gemini Model: gemini-1.5-flash")
        print("   Output: Text completion")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7860,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
