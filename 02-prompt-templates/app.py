import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate

# Load environment variables
load_dotenv()

class PromptTemplateApp:
    def __init__(self):
        self.setup_llm()
        self.setup_templates()
    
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
    
    def setup_templates(self):
        """Define various prompt templates"""
        self.templates = {
            "Product Marketing": {
                "template": """Create a compelling marketing copy for the following product:

Product Name: {product_name}
Target Audience: {target_audience}
Key Features: {key_features}
Tone: {tone}

Marketing Copy:""",
                "variables": ["product_name", "target_audience", "key_features", "tone"]
            },
            
            "Code Explanation": {
                "template": """Explain the following code in simple terms:

Programming Language: {language}
Experience Level: {experience_level}
Code:
{code}

Explanation:""",
                "variables": ["language", "experience_level", "code"]
            },
            
            "Email Generator": {
                "template": """Write a professional email with the following details:

To: {recipient}
Subject: {subject}
Purpose: {purpose}
Tone: {tone}
Key Points: {key_points}

Email:""",
                "variables": ["recipient", "subject", "purpose", "tone", "key_points"]
            },
            
            "Story Creator": {
                "template": """Write a creative story with these elements:

Genre: {genre}
Main Character: {main_character}
Setting: {setting}
Plot Element: {plot_element}
Word Count: Approximately {word_count} words

Story:""",
                "variables": ["genre", "main_character", "setting", "plot_element", "word_count"]
            }
        }
    
    def get_template_inputs(self, template_name):
        """Get input fields for selected template"""
        if template_name in self.templates:
            return self.templates[template_name]["variables"]
        return []
    
    def generate_with_template(self, template_name, *args):
        """Generate content using selected template and inputs"""
        try:
            if template_name not in self.templates:
                return "Please select a template first.", ""
            
            template_info = self.templates[template_name]
            variables = template_info["variables"]
            
            # Create input dictionary
            inputs = {}
            for i, var in enumerate(variables):
                if i < len(args) and args[i]:
                    inputs[var] = args[i]
                else:
                    inputs[var] = f"[{var}]"
            
            # Create prompt template
            prompt_template = PromptTemplate(
                input_variables=variables,
                template=template_info["template"]
            )
            
            # Show formatted prompt
            formatted_prompt = prompt_template.format(**inputs)
            
            # Generate response
            chain = LLMChain(llm=self.llm, prompt=prompt_template)
            response = chain.run(**inputs)
            
            return formatted_prompt, response
        
        except Exception as e:
            return f"Error: {str(e)}", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="LangChain Prompt Templates", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🧩 LangChain Prompt Templates")
            gr.Markdown("**Use PromptTemplate to structure reusable prompts with variables**")
            
            with gr.Row():
                with gr.Column(scale=1):
                    template_dropdown = gr.Dropdown(
                        choices=list(self.templates.keys()),
                        label="Select Template",
                        value="Product Marketing"
                    )
                    
                    # Dynamic input fields
                    input_fields = []
                    for i in range(6):  # Max 6 input fields
                        field = gr.Textbox(
                            label=f"Input {i+1}",
                            visible=False,
                            lines=2
                        )
                        input_fields.append(field)
                    
                    generate_btn = gr.Button("Generate Content", variant="primary")
                    clear_btn = gr.Button("Clear All", variant="secondary")
                
                with gr.Column(scale=2):
                    formatted_prompt = gr.Textbox(
                        label="Formatted Prompt Template",
                        lines=8,
                        interactive=False
                    )
                    
                    generated_output = gr.Textbox(
                        label="Generated Content",
                        lines=12,
                        interactive=False
                    )
            
            # Template examples
            gr.Markdown("### 📝 Available Templates")
            template_examples = {
                "Product Marketing": "Create marketing copy for products with customizable audience and tone",
                "Code Explanation": "Explain code snippets based on language and experience level",
                "Email Generator": "Generate professional emails with specific purpose and tone",
                "Story Creator": "Create stories with genre, characters, and plot elements"
            }
            
            for name, desc in template_examples.items():
                gr.Markdown(f"- **{name}:** {desc}")
            
            def update_inputs(template_name):
                """Update input fields based on selected template"""
                if template_name in self.templates:
                    variables = self.templates[template_name]["variables"]
                    updates = []
                    
                    for i, field in enumerate(input_fields):
                        if i < len(variables):
                            updates.append(gr.update(
                                visible=True,
                                label=variables[i].replace("_", " ").title(),
                                value=""
                            ))
                        else:
                            updates.append(gr.update(visible=False, value=""))
                    
                    return updates
                else:
                    return [gr.update(visible=False, value="") for _ in input_fields]
            
            # Event handlers
            template_dropdown.change(
                fn=update_inputs,
                inputs=[template_dropdown],
                outputs=input_fields
            )
            
            generate_btn.click(
                fn=self.generate_with_template,
                inputs=[template_dropdown] + input_fields,
                outputs=[formatted_prompt, generated_output]
            )
            
            clear_btn.click(
                fn=lambda: [""] * (len(input_fields) + 2),
                outputs=input_fields + [formatted_prompt, generated_output]
            )
            
            # Initialize with default template
            interface.load(
                fn=update_inputs,
                inputs=[template_dropdown],
                outputs=input_fields
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = PromptTemplateApp()
        interface = app.create_interface()
        
        print("🚀 Starting Prompt Templates Demo...")
        print("📝 Schema:")
        print("   Input: Template variables (product_name, audience, etc.)")
        print("   LangChain Module: PromptTemplate")
        print("   Output: Formatted template + LLM completion")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7861,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
