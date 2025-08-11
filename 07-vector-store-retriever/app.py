import os
import gradio as gr
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.document_loaders import TextLoader
from langchain.schema import Document
import tempfile

# Load environment variables
load_dotenv()

class VectorStoreApp:
    def __init__(self):
        self.setup_llm()
        self.setup_embeddings()
        self.vector_store = None
        self.qa_chain = None
        self.documents = []
    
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
    
    def process_text_input(self, text_content):
        """Process text input and create vector store"""
        try:
            if not text_content.strip():
                return "Please enter some text content.", "", ""
            
            # Create document from text
            doc = Document(page_content=text_content)
            
            # Split text into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=50,
                length_function=len
            )
            
            splits = text_splitter.split_documents([doc])
            self.documents = splits
            
            # Create vector store
            self.vector_store = FAISS.from_documents(splits, self.embeddings)
            
            # Create QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
                return_source_documents=True
            )
            
            chunk_info = f"Text processed successfully!\nCreated {len(splits)} chunks for retrieval."
            source_info = f"Vector store created with {len(splits)} document chunks."
            
            return chunk_info, source_info, "Ready to answer questions!"
        
        except Exception as e:
            return f"Error processing text: {str(e)}", "", ""
    
    def process_file_upload(self, file_path):
        """Process uploaded file"""
        try:
            if not file_path:
                return "No file uploaded.", "", ""
            
            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.process_text_input(content)
        
        except Exception as e:
            return f"Error processing file: {str(e)}", "", ""
    
    def query_documents(self, question):
        """Query the vector store"""
        try:
            if not self.qa_chain:
                return "No documents loaded. Please upload text or file first.", ""
            
            if not question.strip():
                return "Please enter a question.", ""
            
            # Get answer and source documents
            result = self.qa_chain({"query": question})
            answer = result["result"]
            source_docs = result["source_documents"]
            
            # Format source information
            sources = []
            for i, doc in enumerate(source_docs, 1):
                content_preview = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                sources.append(f"**Source {i}:**\n{content_preview}")
            
            source_text = "\n\n".join(sources) if sources else "No sources found."
            
            return answer, source_text
        
        except Exception as e:
            return f"Error querying documents: {str(e)}", ""
    
    def similarity_search(self, query, k=3):
        """Perform similarity search"""
        try:
            if not self.vector_store:
                return "No vector store available. Please load documents first."
            
            if not query.strip():
                return "Please enter a search query."
            
            # Perform similarity search
            similar_docs = self.vector_store.similarity_search(query, k=k)
            
            results = []
            for i, doc in enumerate(similar_docs, 1):
                content_preview = doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content
                results.append(f"**Result {i} (Similarity Match):**\n{content_preview}")
            
            return "\n\n".join(results) if results else "No similar documents found."
        
        except Exception as e:
            return f"Error in similarity search: {str(e)}"
    
    def create_interface(self):
        """Create Gradio interface"""
        with gr.Blocks(title="Vector Store & Retriever Demo", theme=gr.themes.Soft()) as interface:
            gr.Markdown("# 📚 Vector Store + Retriever")
            gr.Markdown("**Embedding and retrieval using document vectorization**")
            
            # Document Input Section
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 📄 Load Documents")
                    
                    with gr.Tabs():
                        with gr.Tab("Text Input"):
                            text_input = gr.Textbox(
                                label="Enter text content",
                                placeholder="Paste your document content here...",
                                lines=8
                            )
                            process_text_btn = gr.Button("Process Text", variant="primary")
                        
                        with gr.Tab("File Upload"):
                            file_upload = gr.File(
                                label="Upload text file",
                                file_types=[".txt"]
                            )
                            process_file_btn = gr.Button("Process File", variant="primary")
                    
                    # Example text button
                    example_btn = gr.Button("Load Example Document", variant="secondary")
                
                with gr.Column(scale=1):
                    processing_status = gr.Textbox(
                        label="Processing Status",
                        lines=3,
                        interactive=False
                    )
                    
                    source_info = gr.Textbox(
                        label="Document Info",
                        lines=3,
                        interactive=False
                    )
                    
                    ready_status = gr.Textbox(
                        label="System Status",
                        lines=2,
                        interactive=False
                    )
            
            # Query Section
            gr.Markdown("### 🔍 Query Documents")
            with gr.Row():
                with gr.Column(scale=2):
                    question_input = gr.Textbox(
                        label="Ask a question about your documents",
                        placeholder="What is this document about?",
                        lines=2
                    )
                    
                    with gr.Row():
                        ask_btn = gr.Button("Ask Question", variant="primary")
                        search_btn = gr.Button("Similarity Search", variant="secondary")
                    
                    answer_output = gr.Textbox(
                        label="Answer",
                        lines=6,
                        interactive=False
                    )
                
                with gr.Column(scale=2):
                    sources_output = gr.Textbox(
                        label="Retrieved Sources",
                        lines=10,
                        interactive=False
                    )
            
            # Example document
            example_text = """
            Artificial Intelligence (AI) is transforming the modern world through machine learning, 
            natural language processing, and computer vision technologies. Machine learning algorithms 
            can analyze vast datasets to identify patterns and make predictions. Deep learning, a subset 
            of machine learning, uses neural networks with multiple layers to process complex data.
            
            Natural Language Processing (NLP) enables computers to understand and generate human language. 
            This technology powers chatbots, translation services, and text analysis tools. Recent 
            advances in large language models have dramatically improved NLP capabilities.
            
            Computer vision allows machines to interpret and understand visual information from the world. 
            Applications include autonomous vehicles, medical image analysis, facial recognition, and 
            quality control in manufacturing.
            
            The future of AI includes developments in robotics, autonomous systems, and AI ethics. 
            As AI becomes more prevalent, ensuring responsible development and deployment becomes 
            increasingly important for society.
            """
            
            # Event handlers
            process_text_btn.click(
                fn=self.process_text_input,
                inputs=[text_input],
                outputs=[processing_status, source_info, ready_status]
            )
            
            process_file_btn.click(
                fn=self.process_file_upload,
                inputs=[file_upload],
                outputs=[processing_status, source_info, ready_status]
            )
            
            example_btn.click(
                fn=lambda: example_text.strip(),
                outputs=[text_input]
            )
            
            ask_btn.click(
                fn=self.query_documents,
                inputs=[question_input],
                outputs=[answer_output, sources_output]
            )
            
            search_btn.click(
                fn=self.similarity_search,
                inputs=[question_input],
                outputs=[sources_output]
            )
            
            question_input.submit(
                fn=self.query_documents,
                inputs=[question_input],
                outputs=[answer_output, sources_output]
            )
        
        return interface

def main():
    """Main function to run the app"""
    try:
        app = VectorStoreApp()
        interface = app.create_interface()
        
        print("🚀 Starting Vector Store & Retriever Demo...")
        print("📝 Schema:")
        print("   Input: Upload document + query")
        print("   LangChain Modules: FAISS, RetrievalQA, Embeddings")
        print("   Output: Retrieved content + answer")
        print("\n🌐 Open your browser to interact with the interface")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=7866,
            share=False,
            debug=True
        )
    
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("💡 Make sure to set your GOOGLE_API_KEY in the .env file")

if __name__ == "__main__":
    main()
