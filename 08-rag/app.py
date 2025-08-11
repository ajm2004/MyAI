import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.schema import Document

# Load environment variables
load_dotenv()

class RAGApp:
    def __init__(self):
        self.setup_llm()
        self.setup_embeddings()
        self.setup_rag_prompt()
        self.vector_store = None
        self.rag_chain = None
        self.knowledge_base = {}
    
    def setup_llm(self):
        """Initialize the Gemini LLM"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key,
            temperature=0.3,
            convert_system_message_to_human=True
        )
    
    def setup_embeddings(self):
        """Initialize Google embeddings"""
        api_key = os.getenv("GOOGLE_API_KEY")
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )
    
    def setup_rag_prompt(self):
        """Setup custom RAG prompt template"""
        self.rag_prompt_template = PromptTemplate(
            input_variables=["context", "question"],
            template="""You are an AI assistant tasked with answering questions based on the provided context. 
Use the context information to provide accurate and helpful answers.

Context Information:
{context}

Question: {question}

Instructions:
- Answer based primarily on the provided context
- If the context doesn't contain enough information, clearly state that
- Be specific and cite relevant details from the context
- If the question is not related to the context, politely redirect the user

Answer:"""
        )
    
    def load_knowledge_base(self, knowledge_type):
        """Load predefined knowledge bases"""
        knowledge_bases = {
            "AI & Machine Learning": """
            Machine Learning is a subset of artificial intelligence that enables computers to learn and improve from experience without being explicitly programmed. 

            Key Machine Learning Types:
            1. Supervised Learning: Uses labeled training data to learn input-output mappings. Examples include classification and regression.
            2. Unsupervised Learning: Finds patterns in data without labeled examples. Includes clustering and dimensionality reduction.
            3. Reinforcement Learning: Learns through interaction with an environment using rewards and penalties.

            Deep Learning: A subset of machine learning using neural networks with multiple layers. Particularly effective for image recognition, natural language processing, and complex pattern recognition.

            Natural Language Processing (NLP): Enables computers to understand, interpret, and generate human language. Applications include chatbots, translation, and text analysis.

            Computer Vision: Allows machines to interpret visual information. Used in autonomous vehicles, medical imaging, and facial recognition.

            Popular Frameworks: TensorFlow, PyTorch, Scikit-learn, Keras, and OpenCV are commonly used for ML development.
            """,
            
            "Python Programming": """
            Python is a high-level, interpreted programming language known for its simplicity and readability.

            Key Python Features:
            - Easy-to-read syntax that emphasizes code readability
            - Extensive standard library and third-party packages
            - Cross-platform compatibility
            - Strong community support
            - Object-oriented and functional programming support

            Data Types:
            - Numbers: int, float, complex
            - Sequences: str, list, tuple
            - Mappings: dict
            - Sets: set, frozenset
            - Boolean: bool

            Popular Libraries:
            - NumPy: Numerical computing
            - Pandas: Data analysis and manipulation
            - Matplotlib/Seaborn: Data visualization
            - Requests: HTTP library
            - Flask/Django: Web frameworks
            - TensorFlow/PyTorch: Machine learning

            Python is widely used for web development, data science, artificial intelligence, automation, and scientific computing.
            """,
            
            "Climate Science": """
            Climate change refers to long-term shifts in global temperatures and weather patterns.

            Greenhouse Effect: Natural process where certain gases in Earth's atmosphere trap heat from the sun. Key greenhouse gases include carbon dioxide (CO2), methane (CH4), and water vapor.

            Climate Change Causes:
            - Burning fossil fuels (coal, oil, natural gas)
            - Deforestation and land use changes
            - Industrial processes and agriculture
            - Transportation emissions

            Observed Effects:
            - Rising global temperatures
            - Melting ice caps and glaciers
            - Sea level rise
            - More frequent extreme weather events
            - Shifts in precipitation patterns

            Mitigation Strategies:
            - Renewable energy (solar, wind, hydroelectric)
            - Energy efficiency improvements
            - Carbon capture and storage
            - Sustainable transportation
            - Forest conservation and reforestation

            Adaptation measures include building resilient infrastructure, developing drought-resistant crops, and planning for sea level rise.
            """,
            
            "Space Exploration": """
            Space exploration involves the investigation of outer space through crewed and uncrewed spacecraft.

            Major Space Agencies:
            - NASA (United States): Leading in planetary exploration and human spaceflight
            - ESA (European Space Agency): Collaborative European space program
            - Roscosmos (Russia): Historic achievements in space exploration
            - CNSA (China): Rapidly growing space program
            - ISRO (India): Cost-effective space missions

            Key Milestones:
            - 1957: Sputnik 1, first artificial satellite
            - 1961: Yuri Gagarin, first human in space
            - 1969: Apollo 11 moon landing
            - 1990: Hubble Space Telescope launch
            - 1998: International Space Station construction begins

            Current Missions:
            - Mars rovers and exploration
            - James Webb Space Telescope observations
            - Artemis lunar program
            - Commercial space flights
            - Exoplanet discovery missions

            Future goals include establishing permanent lunar bases, Mars colonization, and asteroid mining.
            """
        }
        
        return knowledge_bases.get(knowledge_type, "")
    
    def create_rag_system(self, knowledge_type, custom_text=""):
        """Create RAG system with selected knowledge base"""
        try:
            # Get knowledge content
            if custom_text.strip():
                content = custom_text
                kb_name = "Custom Knowledge Base"
            else:
                content = self.load_knowledge_base(knowledge_type)
                kb_name = knowledge_type
                
            if not content:
                return f"No content available for {knowledge_type}", ""
            
            # Create document
            doc = Document(page_content=content)
            
            # Split into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=600,
                chunk_overlap=100,
                length_function=len
            )
            
            chunks = text_splitter.split_documents([doc])
            
            # Create vector store
            self.vector_store = FAISS.from_documents(chunks, self.embeddings)
            
            # Create RAG chain
            self.rag_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
                return_source_documents=True,
                chain_type_kwargs={"prompt": self.rag_prompt_template}
            )
            
            status = f"✅ RAG system created for: {kb_name}\n📄 Processed {len(chunks)} knowledge chunks"
            info = f"Knowledge Base: {kb_name}\nChunks: {len(chunks)}\nReady for questions!"
            
            return status, info
        
        except Exception as e:
            return f"❌ Error creating RAG system: {str(e)}", ""
    
    def ask_rag_question(self, question):
        """Ask question to RAG system"""
        try:
            if not self.rag_chain:
                return "Please create a RAG system first by selecting a knowledge base.", ""
            
            if not question.strip():
                return "Please enter a question.", ""
            
            # Get RAG response
            result = self.rag_chain({"query": question})
            answer = result["result"]
            source_docs = result["source_documents"]
            
            # Format retrieved context
            context_info = []
            for i, doc in enumerate(source_docs, 1):
                content_preview = doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content
                context_info.append(f"**Context {i}:**\n{content_preview}")
            
            context_text = "\n\n".join(context_info) if context_info else "No context retrieved."
            
            return answer, context_text
        
        except Exception as e:
            return f"Error answering question: {str(e)}", ""
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="RAG (Retrieval-Augmented Generation)", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 🧠🔍 RAG (Retrieval-Augmented Generation)")
            gr.Markdown("**Use vector store with Gemini for knowledge-augmented responses**")
            
            # Knowledge Base Setup
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 📚 Select Knowledge Base")
                    
                    knowledge_dropdown = gr.Dropdown(
                        choices=["AI & Machine Learning", "Python Programming", "Climate Science", "Space Exploration"],
                        label="Predefined Knowledge Base",
                        value="AI & Machine Learning"
                    )
                    
                    custom_knowledge = gr.Textbox(
                        label="Or Enter Custom Knowledge",
                        placeholder="Enter your own knowledge base content here...",
                        lines=8
                    )
                    
                    create_rag_btn = gr.Button("Create RAG System", variant="primary")
                
                with gr.Column(scale=1):
                    setup_status = gr.Textbox(
                        label="Setup Status",
                        lines=4,
                        interactive=False
                    )
                    
                    system_info = gr.Textbox(
                        label="System Information",
                        lines=4,
                        interactive=False
                    )
            
            # Question & Answer Section
            gr.Markdown("### ❓ Ask Your Knowledge Base")
            with gr.Row():
                with gr.Column(scale=2):
                    question_input = gr.Textbox(
                        label="Your Question",
                        placeholder="Ask anything about the loaded knowledge base...",
                        lines=3
                    )
                    
                    ask_btn = gr.Button("Ask Question", variant="primary")
                    
                    rag_answer = gr.Textbox(
                        label="RAG Answer",
                        lines=8,
                        interactive=False
                    )
                
                with gr.Column(scale=2):
                    retrieved_context = gr.Textbox(
                        label="Retrieved Context",
                        lines=12,
                        interactive=False
                    )
            
            # Example questions for each knowledge base
            gr.Markdown("### 💡 Example Questions by Knowledge Base")
            
            examples = {
                "AI & Machine Learning": [
                    "What is the difference between supervised and unsupervised learning?",
                    "What are the main applications of computer vision?",
                    "Which frameworks are popular for machine learning?"
                ],
                "Python Programming": [
                    "What are the key features of Python?",
                    "What data types does Python support?",
                    "Which libraries are used for data science in Python?"
                ],
                "Climate Science": [
                    "What are the main causes of climate change?",
                    "What is the greenhouse effect?",
                    "What are some climate change mitigation strategies?"
                ],
                "Space Exploration": [
                    "What are the major space agencies?",
                    "What are some key milestones in space exploration?",
                    "What are the current goals of space exploration?"
                ]
            }
            
            for knowledge_type, questions in examples.items():
                gr.Markdown(f"**{knowledge_type}:**")
                for question in questions:
                    gr.Markdown(f"- {question}")
            
            # Event handlers
            create_rag_btn.click(
                fn=self.create_rag_system,
                inputs=[knowledge_dropdown, custom_knowledge],
                outputs=[setup_status, system_info]
            )
            
            ask_btn.click(
                fn=self.ask_rag_question,
                inputs=[question_input],
                outputs=[rag_answer, retrieved_context]
            )
            
            question_input.submit(
                fn=self.ask_rag_question,
                inputs=[question_input],
                outputs=[rag_answer, retrieved_context]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = RAGApp()
        interface = app.create_interface()
        
        print("🚀 Starting RAG Demo...")
        print("📝 Schema:")
        print("   Input: Query over knowledge base")
        print("   LangChain Modules: RetrievalQA + Gemini + FAISS")
        print("   Output: RAG-generated answer with sources")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7867,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
