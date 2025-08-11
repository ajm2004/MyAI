"""
Module launcher that automatically starts individual modules
"""

import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path
import threading
import signal

class ModuleLauncher:
    def __init__(self):
        self.running_processes = {}
        self.base_port = 7860
        
    def get_module_info(self, module_num):
        """Get module information by number"""
        modules = {
            1: {"name": "llm-base-completion", "title": "🤖 LLM Base Completion"},
            2: {"name": "prompt-templates", "title": "📝 Prompt Templates"},
            3: {"name": "chains", "title": "🔗 Chains"},
            4: {"name": "agents", "title": "🕵️ Agents"},
            5: {"name": "tools", "title": "🛠️ Tools"},
            6: {"name": "memory", "title": "🧠 Memory"},
            7: {"name": "vector-store-retriever", "title": "🔍 Vector Store & Retriever"},
            8: {"name": "rag", "title": "📚 RAG"},
            9: {"name": "full-sandbox", "title": "🎪 Full Sandbox"}
        }
        return modules.get(module_num, {"name": f"module-{module_num}", "title": f"Module {module_num}"})
    
    def check_module_exists(self, module_num):
        """Check if module directory and app.py exist"""
        module_info = self.get_module_info(module_num)
        module_dir = f"{module_num:02d}-{module_info['name']}"
        app_path = Path(module_dir, 'app.py')
        return app_path.exists()
    
    def get_module_port(self, module_num):
        """Get the port number for a module"""
        return self.base_port + module_num - 1
    
    def launch_module(self, module_num, auto_open=True):
        """Launch a specific module"""
        if not self.check_module_exists(module_num):
            print(f"❌ Module {module_num} not found!")
            return False
        
        module_info = self.get_module_info(module_num)
        module_dir = f"{module_num:02d}-{module_info['name']}"
        port = self.get_module_port(module_num)
        
        print(f"🚀 Starting {module_info['title']}...")
        print(f"📁 Directory: {module_dir}")
        print(f"🌐 Port: {port}")
        
        try:
            # Change to module directory
            original_dir = os.getcwd()
            os.chdir(module_dir)
            
            # Set environment variable for port
            env = os.environ.copy()
            env['GRADIO_SERVER_PORT'] = str(port)
            
            # Start the module
            process = subprocess.Popen(
                [sys.executable, 'app.py'],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Store the process
            self.running_processes[module_num] = {
                'process': process,
                'module_dir': module_dir,
                'port': port,
                'title': module_info['title']
            }
            
            # Return to original directory
            os.chdir(original_dir)
            
            # Wait a moment for the server to start
            time.sleep(3)
            
            # Open browser if requested
            if auto_open:
                module_url = f"http://localhost:{port}"
                webbrowser.open(module_url)
                print(f"🌐 Opened {module_url}")
            
            print(f"✅ {module_info['title']} is running on port {port}")
            return True
            
        except Exception as e:
            print(f"❌ Error starting module {module_num}: {e}")
            os.chdir(original_dir)
            return False
    
    def stop_module(self, module_num):
        """Stop a specific module"""
        if module_num in self.running_processes:
            process_info = self.running_processes[module_num]
            process_info['process'].terminate()
            del self.running_processes[module_num]
            print(f"🛑 Stopped {process_info['title']}")
            return True
        return False
    
    def stop_all_modules(self):
        """Stop all running modules"""
        for module_num in list(self.running_processes.keys()):
            self.stop_module(module_num)
    
    def list_running_modules(self):
        """List all currently running modules"""
        if not self.running_processes:
            print("📭 No modules are currently running")
            return
        
        print("🏃 Currently running modules:")
        for module_num, info in self.running_processes.items():
            print(f"  {module_num}. {info['title']} - http://localhost:{info['port']}")
    
    def interactive_launcher(self):
        """Interactive module launcher"""
        try:
            while True:
                print("\n" + "="*60)
                print("🚀 LangChain Module Launcher")
                print("="*60)
                
                # Show running modules
                self.list_running_modules()
                
                print("\n📋 Available Actions:")
                print("1-9: Launch module 1-9")
                print("s: Stop a module")
                print("l: List running modules") 
                print("x: Stop all modules")
                print("q: Quit")
                
                choice = input("\n🎯 Enter choice: ").strip().lower()
                
                if choice == 'q':
                    self.stop_all_modules()
                    print("👋 Goodbye!")
                    break
                elif choice == 'l':
                    self.list_running_modules()
                elif choice == 's':
                    module_num = input("Enter module number to stop (1-9): ").strip()
                    if module_num.isdigit() and 1 <= int(module_num) <= 9:
                        self.stop_module(int(module_num))
                    else:
                        print("❌ Invalid module number")
                elif choice == 'x':
                    self.stop_all_modules()
                elif choice.isdigit() and 1 <= int(choice) <= 9:
                    module_num = int(choice)
                    if module_num not in self.running_processes:
                        self.launch_module(module_num)
                    else:
                        print(f"⚠️ Module {module_num} is already running!")
                        port = self.get_module_port(module_num)
                        webbrowser.open(f"http://localhost:{port}")
                else:
                    print("❌ Invalid choice")
                
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Interrupted by user")
            self.stop_all_modules()

def main():
    launcher = ModuleLauncher()
    
    # Handle command line arguments
    if len(sys.argv) > 1:
        try:
            module_num = int(sys.argv[1])
            if 1 <= module_num <= 9:
                print(f"🚀 Launching Module {module_num}...")
                if launcher.launch_module(module_num):
                    print(f"✅ Module {module_num} started successfully!")
                    print("Press Ctrl+C to stop")
                    try:
                        # Keep the launcher running
                        while True:
                            time.sleep(1)
                    except KeyboardInterrupt:
                        launcher.stop_all_modules()
                        print("\n👋 Module stopped")
                else:
                    print(f"❌ Failed to launch Module {module_num}")
            else:
                print("❌ Module number must be between 1 and 9")
        except ValueError:
            print("❌ Invalid module number")
    else:
        # Interactive mode
        launcher.interactive_launcher()

if __name__ == "__main__":
    main()
