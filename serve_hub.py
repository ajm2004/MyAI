"""
Simple web server for LangChain Practice Hub
Serves the index.html and provides proper navigation
"""

import http.server
import socketserver
import webbrowser
import threading
import time
import os
from pathlib import Path

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler to serve files with proper MIME types"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    def handle_one_request(self):
        """Handle a single HTTP request with better error handling"""
        try:
            super().handle_one_request()
        except ConnectionAbortedError:
            # Client disconnected, ignore silently
            pass
        except Exception as e:
            print(f"Request handling error: {e}")
    
    def end_headers(self):
        # Add CORS headers for local development
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()
    
    def do_POST(self):
        """Handle POST requests for module launching"""
        if self.path.startswith('/launch/'):
            module_number = self.path.split('/')[-1]
            self.launch_module(module_number)
        else:
            self.send_error(404, "Endpoint not found")
    
    def launch_module(self, module_number):
        """Launch a specific module"""
        try:
            # Find the module directory
            import glob
            import subprocess
            import sys
            import json
            import threading
            import time
            
            module_dirs = glob.glob(f'0{module_number}-*')
            
            if not module_dirs:
                self.send_json_response({
                    'success': False,
                    'error': f'Module {module_number} directory not found'
                })
                return
            
            module_dir = module_dirs[0]
            app_path = os.path.join(module_dir, 'app.py')
            
            if not os.path.exists(app_path):
                self.send_json_response({
                    'success': False,
                    'error': f'app.py not found in {module_dir}'
                })
                return
            
            # Launch the module in a new process
            def run_module():
                try:
                    # Change to module directory and run app.py
                    original_dir = os.getcwd()
                    os.chdir(module_dir)
                    
                    # Start the process
                    process = subprocess.Popen([sys.executable, 'app.py'], 
                                             stdout=subprocess.PIPE, 
                                             stderr=subprocess.PIPE)
                    
                    # Store process for cleanup if needed
                    if not hasattr(self.server, 'module_processes'):
                        self.server.module_processes = {}
                    self.server.module_processes[module_number] = process
                    
                except Exception as e:
                    print(f"Error running module {module_number}: {e}")
                finally:
                    # Change back to main directory
                    os.chdir(original_dir)
            
            # Start module in background thread
            thread = threading.Thread(target=run_module, daemon=True)
            thread.start()
            
            # Give it a moment to start
            time.sleep(1)
            
            # Calculate Gradio port (default 7860 + module offset)
            base_port = 7860
            port = base_port + int(module_number) - 1
            
            self.send_json_response({
                'success': True,
                'url': f'http://localhost:{port}',
                'message': f'Module {module_number} starting on port {port}...'
            })
            
        except Exception as e:
            self.send_json_response({
                'success': False,
                'error': str(e)
            })
    
    def send_json_response(self, data):
        """Send a JSON response"""
        import json
        json_data = json.dumps(data).encode('utf-8')
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Content-Length', len(json_data))
        self.end_headers()
        self.wfile.write(json_data)

    def do_GET(self):
        # Redirect root to index.html
        if self.path == '/':
            self.path = '/index.html'
        
        # Handle .py file requests (show info instead of downloading)
        if self.path.endswith('.py'):
            self.send_python_file_info()
            return
            
        # Handle .md file requests (render as HTML)
        if self.path.endswith('.md'):
            self.send_markdown_as_html()
            return
        
        # Default handling
        super().do_GET()
    
    def send_python_file_info(self):
        """Send information about Python files instead of downloading them"""
        file_path = self.path.lstrip('/')
        
        if not Path(file_path).exists():
            self.send_error(404, "File not found")
            return
        
        module_name = file_path.split('/')[0] if '/' in file_path else "Unknown"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Module: {module_name}</title>
            <style>
                body {{ 
                    font-family: Arial, sans-serif; 
                    max-width: 800px; 
                    margin: 50px auto; 
                    padding: 20px;
                    background: #f5f5f5;
                }}
                .container {{
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 20px;
                    border-radius: 10px;
                    text-align: center;
                    margin-bottom: 20px;
                }}
                .btn {{
                    background: #4CAF50;
                    color: white;
                    padding: 12px 24px;
                    border: none;
                    border-radius: 6px;
                    text-decoration: none;
                    display: inline-block;
                    margin: 10px 5px;
                    cursor: pointer;
                }}
                .btn:hover {{ background: #45a049; }}
                .btn-secondary {{
                    background: #2196F3;
                }}
                .btn-secondary:hover {{ background: #1976D2; }}
                .code-info {{
                    background: #f8f9fa;
                    padding: 15px;
                    border-radius: 8px;
                    border-left: 4px solid #4CAF50;
                    margin: 20px 0;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🐍 Python Module</h1>
                    <h2>{module_name}</h2>
                </div>
                
                <div class="code-info">
                    <h3>📂 File: {file_path}</h3>
                    <p>This is a Python application file that needs to be run from the command line.</p>
                </div>
                
                <h3>🚀 How to Run This Module:</h3>
                <ol>
                    <li>Open terminal/command prompt</li>
                    <li>Navigate to the project directory</li>
                    <li>Run: <code>cd {module_name}</code></li>
                    <li>Run: <code>python app.py</code></li>
                    <li>Open the displayed URL in your browser</li>
                </ol>
                
                <h3>⚡ Quick Options:</h3>
                <a href="javascript:history.back()" class="btn btn-secondary">← Go Back</a>
                <a href="/" class="btn">🏠 Return to Hub</a>
                <button onclick="showInstructions()" class="btn" style="background: #FF9800;">📋 Show Full Instructions</button>
                
                <div id="instructions" style="display: none; margin-top: 20px; padding: 20px; background: #e3f2fd; border-radius: 8px;">
                    <h4>📋 Complete Setup Instructions:</h4>
                    <pre style="background: #333; color: white; padding: 15px; border-radius: 5px; overflow-x: auto;">
# Option 1: Run specific module
cd {module_name}
python app.py

# Option 2: Use the master launcher
python run_hub.py

# Option 3: Quick setup and run
python setup.py
cd {module_name}
python app.py</pre>
                    <p><strong>Note:</strong> Make sure you have created a .env file with your Google API key!</p>
                </div>
            </div>
            
            <script>
                function showInstructions() {{
                    const instructions = document.getElementById('instructions');
                    instructions.style.display = instructions.style.display === 'none' ? 'block' : 'none';
                }}
            </script>
        </body>
        </html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html_content.encode())
    
    def send_markdown_as_html(self):
        """Convert markdown to HTML for viewing"""
        file_path = self.path.lstrip('/')
        
        if not Path(file_path).exists():
            self.send_error(404, "File not found")
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple markdown to HTML conversion
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>{file_path}</title>
                <style>
                    body {{ 
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
                        max-width: 900px; 
                        margin: 20px auto; 
                        padding: 20px;
                        line-height: 1.6;
                        background: #fafafa;
                    }}
                    .container {{
                        background: white;
                        padding: 40px;
                        border-radius: 10px;
                        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 20px;
                        border-radius: 10px;
                        text-align: center;
                        margin-bottom: 30px;
                    }}
                    pre {{ 
                        background: #f8f9fa; 
                        padding: 15px; 
                        border-radius: 5px; 
                        overflow-x: auto;
                        border-left: 4px solid #4CAF50;
                    }}
                    code {{ 
                        background: #f8f9fa; 
                        padding: 2px 6px; 
                        border-radius: 3px; 
                    }}
                    h1, h2, h3 {{ color: #333; }}
                    .btn {{
                        background: #4CAF50;
                        color: white;
                        padding: 10px 20px;
                        border: none;
                        border-radius: 6px;
                        text-decoration: none;
                        display: inline-block;
                        margin: 5px;
                    }}
                </style>
                <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>📖 Documentation</h1>
                        <p>{file_path}</p>
                    </div>
                    
                    <a href="javascript:history.back()" class="btn">← Go Back</a>
                    <a href="/" class="btn">🏠 Return to Hub</a>
                    
                    <div id="content"></div>
                </div>
                
                <script>
                    document.getElementById('content').innerHTML = marked.parse(`{content.replace('`', '\\`')}`);
                </script>
            </body>
            </html>
            """
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(html_content.encode())
            
        except Exception as e:
            self.send_error(500, f"Error reading file: {e}")

def start_server(port=8000):
    """Start the web server with better error handling"""
    max_retries = 5
    
    for attempt in range(max_retries):
        try:
            with socketserver.TCPServer(("", port), CustomHTTPRequestHandler) as httpd:
                print(f"🌐 LangChain Practice Hub server started!")
                print(f"📍 URL: http://localhost:{port}")
                print(f"🏠 Home: http://localhost:{port}/index.html")
                print("📜 Press Ctrl+C to stop the server")
                
                # Open browser after a short delay
                threading.Timer(1.5, lambda: webbrowser.open(f'http://localhost:{port}')).start()
                
                httpd.serve_forever()
                break
                
        except OSError as e:
            if "Address already in use" in str(e):
                print(f"❌ Port {port} is already in use. Trying port {port + 1}...")
                port += 1
                if attempt == max_retries - 1:
                    print(f"❌ Could not find an available port after {max_retries} attempts")
                    return
            else:
                print(f"❌ Server error: {e}")
                return
        except KeyboardInterrupt:
            print("\n👋 Server stopped by user")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            if attempt < max_retries - 1:
                print(f"🔄 Retrying... (attempt {attempt + 2}/{max_retries})")
                time.sleep(2)
            else:
                print("❌ Max retries reached. Server failed to start.")
                return

if __name__ == "__main__":
    print("🚀 Starting LangChain Practice Hub Web Server...")
    start_server()
