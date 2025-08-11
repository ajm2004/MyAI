import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import PromptTemplate

# Load environment variables
load_dotenv()

class ChainsApp:
    def __init__(self):
        self.setup_llm()
        self.setup_chains()
    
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
    
    def setup_chains(self):
        """Setup various chain types"""
        # Chain 1: Content Summarization
        summary_template = """Summarize the following text in 2-3 sentences:

Text: {original_text}

Summary:"""
        
        self.summary_prompt = PromptTemplate(
            input_variables=["original_text"],
            template=summary_template
        )
        
        self.summary_chain = LLMChain(
            llm=self.llm,
            prompt=self.summary_prompt,
            output_key="summary"
        )
        
        # Chain 2: Title Generation
        title_template = """Create a catchy, engaging title for this content:

Content Summary: {summary}

Title:"""
        
        self.title_prompt = PromptTemplate(
            input_variables=["summary"],
            template=title_template
        )
        
        self.title_chain = LLMChain(
            llm=self.llm,
            prompt=self.title_prompt,
            output_key="title"
        )
        
        # Chain 3: Hashtag Generation
        hashtag_template = """Generate 5-7 relevant hashtags for this content:

Title: {title}
Summary: {summary}

Hashtags (format: #hashtag1 #hashtag2 #hashtag3):"""
        
        self.hashtag_prompt = PromptTemplate(
            input_variables=["title", "summary"],
            template=hashtag_template
        )
        
        self.hashtag_chain = LLMChain(
            llm=self.llm,
            prompt=self.hashtag_prompt,
            output_key="hashtags"
        )
        
        # Sequential Chain combining all steps
        self.overall_chain = SequentialChain(
            chains=[self.summary_chain, self.title_chain, self.hashtag_chain],
            input_variables=["original_text"],
            output_variables=["summary", "title", "hashtags"],
            verbose=True
        )
    
    def process_with_chains(self, text, show_steps):
        """Process text through the chain sequence"""
        try:
            if not text.strip():
                return "Please enter some text to process.", "", "", ""
            
            if show_steps:
                # Show step-by-step processing
                step1_result = self.summary_chain.run(original_text=text)
                step2_result = self.title_chain.run(summary=step1_result)
                step3_result = self.hashtag_chain.run(title=step2_result, summary=step1_result)
                
                steps_output = f"""**Step 1 - Summarization:**
{step1_result}

**Step 2 - Title Generation:**
{step2_result}

**Step 3 - Hashtag Generation:**
{step3_result}"""
                
                return steps_output, step1_result, step2_result, step3_result
            else:
                # Run the full sequential chain
                result = self.overall_chain.run(original_text=text)
                return "Processing completed!", result["summary"], result["title"], result["hashtags"]
        
        except Exception as e:
            return f"Error: {str(e)}", "", "", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain Chains Demo", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🔄 LangChain Chains")
            gr.Markdown("**Chain multiple prompts and models for multi-step processing**")
            
            with gr.Row():
                with gr.Column(scale=2):
                    input_text = gr.Textbox(
                        label="Enter your text content",
                        placeholder="Paste an article, blog post, or any text you want to process...",
                        lines=8
                    )
                    
                    show_steps = gr.Checkbox(
                        label="Show step-by-step processing",
                        value=True
                    )
                    
                    process_btn = gr.Button("Process with Chains", variant="primary")
                    clear_btn = gr.Button("Clear All", variant="secondary")
                
                with gr.Column(scale=2):
                    steps_output = gr.Textbox(
                        label="Processing Steps",
                        lines=10,
                        interactive=False
                    )
            
            # Output sections
            with gr.Row():
                with gr.Column():
                    summary_output = gr.Textbox(
                        label="📝 Summary",
                        lines=3,
                        interactive=False
                    )
                
                with gr.Column():
                    title_output = gr.Textbox(
                        label="📰 Generated Title",
                        lines=2,
                        interactive=False
                    )
                
                with gr.Column():
                    hashtags_output = gr.Textbox(
                        label="🏷️ Hashtags",
                        lines=2,
                        interactive=False
                    )
            
            # Chain explanation
            gr.Markdown("### 🔗 Chain Process")
            gr.Markdown("""
This demo uses **SequentialChain** to process text through multiple steps:

1. **Summarization Chain:** Condenses the input text into key points
2. **Title Generation Chain:** Creates an engaging title based on the summary
3. **Hashtag Generation Chain:** Generates relevant hashtags using both title and summary

Each chain feeds its output to the next chain, creating a complete content processing pipeline.
            """)
            
            # Example content
            gr.Markdown("### 📄 Example Content")
            example_text = """
            Artificial Intelligence has revolutionized the way we approach problem-solving and automation. 
            Machine learning algorithms can now process vast amounts of data to identify patterns and make 
            predictions with remarkable accuracy. From healthcare to finance, AI applications are transforming 
            industries by enabling more efficient decision-making processes. Natural Language Processing allows 
            computers to understand and generate human language, while computer vision enables machines to 
            interpret visual information. As AI continues to evolve, it promises to unlock new possibilities 
            in research, creativity, and human-computer interaction.
            """
            
            example_btn = gr.Button("Use Example Text", variant="secondary")
            
            # Event handlers
            process_btn.click(
                fn=self.process_with_chains,
                inputs=[input_text, show_steps],
                outputs=[steps_output, summary_output, title_output, hashtags_output]
            )
            
            clear_btn.click(
                fn=lambda: ("", False, "", "", "", ""),
                outputs=[input_text, show_steps, steps_output, summary_output, title_output, hashtags_output]
            )
            
            example_btn.click(
                fn=lambda: example_text.strip(),
                outputs=[input_text]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = ChainsApp()
        interface = app.create_interface()
        
        print("🚀 Starting Chains Demo...")
        print("📝 Schema:")
        print("   Input: Original text content")
        print("   LangChain Module: SequentialChain")
        print("   Process: Summarize → Title → Hashtags")
        print("   Output: Multi-step processed results")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7862,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
