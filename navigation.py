"""
Shared navigation utilities for LangChain Practice modules
"""

def get_navigation_html():
    """Returns HTML for module navigation"""
    return """
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 15px;
        border-radius: 10px;
        margin-bottom: 20px;
        color: white;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    ">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.5rem;">🚀</span>
                <strong style="font-size: 1.2rem;">LangChain Practice Hub</strong>
            </div>
            <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <a href="../index.html" style="
                    background: rgba(255,255,255,0.2);
                    color: white;
                    padding: 8px 15px;
                    text-decoration: none;
                    border-radius: 20px;
                    font-size: 0.9rem;
                    transition: all 0.3s ease;
                    border: 1px solid rgba(255,255,255,0.3);
                " onmouseover="this.style.background='rgba(255,255,255,0.3)'" 
                   onmouseout="this.style.background='rgba(255,255,255,0.2)'">
                    🏠 Home
                </a>
            </div>
        </div>
    </div>
    """

def get_module_links_html():
    """Returns HTML for quick module navigation"""
    modules = [
        ("01-llm-base-completion", "🤖 LLM Base", "Direct AI interaction"),
        ("02-prompt-templates", "📝 Templates", "Structured prompts"),
        ("03-chains", "🔗 Chains", "Multi-step workflows"),
        ("04-agents", "🕵️ Agents", "Intelligent reasoning"),
        ("05-tools", "🛠️ Tools", "AI capabilities"),
        ("06-memory", "🧠 Memory", "Context persistence"),
        ("07-vector-store-retriever", "🔍 Vector Store", "Semantic search"),
        ("08-rag", "📚 RAG", "Knowledge retrieval"),
        ("09-full-sandbox", "🎪 Sandbox", "Complete integration")
    ]
    
    links_html = """
    <div style="
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
        border-left: 4px solid #667eea;
    ">
        <h3 style="margin: 0 0 15px 0; color: #333;">🧭 Quick Navigation</h3>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px;">
    """
    
    for folder, title, desc in modules:
        links_html += f"""
            <a href="../{folder}/app.py" style="
                display: block;
                background: white;
                padding: 12px;
                border-radius: 8px;
                text-decoration: none;
                color: #333;
                border: 1px solid #e9ecef;
                transition: all 0.3s ease;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 8px rgba(0,0,0,0.1)'"
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.05)'">
                <div style="font-weight: 600; margin-bottom: 4px;">{title}</div>
                <div style="font-size: 0.85rem; color: #666;">{desc}</div>
            </a>
        """
    
    links_html += """
        </div>
        <div style="margin-top: 15px; text-align: center;">
            <a href="../index.html" style="
                background: #667eea;
                color: white;
                padding: 10px 20px;
                border-radius: 25px;
                text-decoration: none;
                font-weight: 600;
                display: inline-block;
                transition: all 0.3s ease;
            " onmouseover="this.style.background='#5a6fd8'"
               onmouseout="this.style.background='#667eea'">
                🏠 Return to Main Hub
            </a>
        </div>
    </div>
    """
    
    return links_html

def get_current_module_info(module_name, description):
    """Returns HTML for current module information"""
    return f"""
    <div style="
        background: linear-gradient(135deg, #4CAF50 0%, #45a049 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        text-align: center;
    ">
        <h2 style="margin: 0 0 10px 0;">{module_name}</h2>
        <p style="margin: 0; opacity: 0.9; font-size: 1.1rem;">{description}</p>
    </div>
    """

def get_footer_html():
    """Returns HTML for module footer"""
    return """
    <div style="
        background: #333;
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-top: 30px;
        text-align: center;
    ">
        <p style="margin: 0 0 10px 0;">🚀 LangChain Practice Hub</p>
        <p style="margin: 0; opacity: 0.7; font-size: 0.9rem;">
            Built for hands-on AI learning | 
            <a href="../README.md" style="color: #4CAF50;">Documentation</a> | 
            <a href="../index.html" style="color: #4CAF50;">All Modules</a>
        </p>
    </div>
    """

# CSS for enhanced styling
ENHANCED_CSS = """
<style>
    .gradio-container {
        max-width: 1200px !important;
        margin: 0 auto !important;
    }
    
    .navigation-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .module-card {
        background: white;
        border-radius: 12px;
        padding: 25px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border: 1px solid #e9ecef;
        margin: 20px 0;
    }
    
    .info-box {
        background: #e3f2fd;
        border-left: 4px solid #2196F3;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
    }
    
    .success-box {
        background: #e8f5e9;
        border-left: 4px solid #4CAF50;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
    }
    
    .warning-box {
        background: #fff3e0;
        border-left: 4px solid #FF9800;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
    }
</style>
"""
