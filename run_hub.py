"""
LangChain Practice Hub - Master Launcher
Run all modules with navigation support
"""

import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    required_packages = [
        'gradio',
        'langchain',
        'google-generativeai',
        'faiss-cpu',
        'python-dotenv'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:", missing_packages)
        print("📦 Install them with: pip install", " ".join(missing_packages))
        return False
    
    return True

def check_env_file():
    """Check if .env file exists with required API key"""
    env_path = Path('.env')
    if not env_path.exists():
        print("❌ .env file not found!")
        print("📝 Create .env file with your Google API key:")
        print("   GOOGLE_API_KEY=your_api_key_here")
        return False
    
    with open(env_path, 'r') as f:
        content = f.read()
        if 'GOOGLE_API_KEY' not in content:
            print("❌ GOOGLE_API_KEY not found in .env file!")
            return False
    
    return True

def get_available_modules():
    """Get list of available modules"""
    modules = []
    for i in range(1, 10):
        module_dir = f"{i:02d}-{get_module_name(i)}"
        if Path(module_dir).exists() and Path(module_dir, 'app.py').exists():
            modules.append((i, module_dir, get_module_title(i)))
    return modules

def get_module_name(num):
    """Get module folder name by number"""
    names = {
        1: "llm-base-completion",
        2: "prompt-templates", 
        3: "chains",
        4: "agents",
        5: "tools",
        6: "memory",
        7: "vector-store-retriever",
        8: "rag",
        9: "full-sandbox"
    }
    return names.get(num, f"module-{num}")

def get_module_title(num):
    """Get module display title by number"""
    titles = {
        1: "🤖 LLM Base Completion",
        2: "📝 Prompt Templates",
        3: "🔗 Chains", 
        4: "🕵️ Agents",
        5: "🛠️ Tools",
        6: "🧠 Memory",
        7: "🔍 Vector Store & Retriever",
        8: "📚 RAG (Retrieval-Augmented Generation)",
        9: "🎪 Full Sandbox"
    }
    return titles.get(num, f"Module {num}")

def run_module(module_num):
    """Run a specific module"""
    module_dir = f"{module_num:02d}-{get_module_name(module_num)}"
    app_path = Path(module_dir, 'app.py')
    
    if not app_path.exists():
        print(f"❌ Module {module_num} not found: {app_path}")
        return False
    
    print(f"🚀 Starting {get_module_title(module_num)}...")
    print(f"📁 Directory: {module_dir}")
    
    try:
        # Change to module directory and run app
        os.chdir(module_dir)
        result = subprocess.run([sys.executable, 'app.py'], 
                              capture_output=False, text=True)
        os.chdir('..')
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running module {module_num}: {e}")
        os.chdir('..')
        return False

def open_hub():
    """Open the main hub in browser"""
    hub_path = Path('index.html').absolute()
    if hub_path.exists():
        webbrowser.open(f'file://{hub_path}')
        print(f"🌐 Opened LangChain Practice Hub: {hub_path}")
    else:
        print("❌ index.html not found!")

def show_menu():
    """Show interactive menu"""
    modules = get_available_modules()
    
    print("\n" + "="*60)
    print("🚀 LangChain Practice Hub - Master Launcher")
    print("="*60)
    
    print("\n📋 Available Options:")
    print("0️⃣  Open Web Hub (index.html)")
    
    for num, module_dir, title in modules:
        print(f"{num}️⃣  {title}")
    
    print("🔄 r  - Refresh/Reload menu")
    print("📦 s  - Run setup check")
    print("❌ q  - Quit")
    
    print("\n" + "-"*60)
    choice = input("🎯 Select option (0-9, r, s, q): ").strip().lower()
    
    if choice == 'q':
        print("👋 Goodbye!")
        return False
    elif choice == 'r':
        return True
    elif choice == 's':
        run_setup_check()
        return True
    elif choice == '0':
        open_hub()
        return True
    elif choice.isdigit() and 1 <= int(choice) <= 9:
        module_num = int(choice)
        if any(num == module_num for num, _, _ in modules):
            run_module(module_num)
        else:
            print(f"❌ Module {module_num} not available!")
        return True
    else:
        print("❌ Invalid choice! Please try again.")
        return True

def run_setup_check():
    """Run comprehensive setup check"""
    print("\n🔍 Running Setup Check...")
    print("-"*40)
    
    # Check Python version
    python_version = sys.version_info
    print(f"🐍 Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    if python_version < (3, 8):
        print("⚠️  Python 3.8+ recommended")
    else:
        print("✅ Python version OK")
    
    # Check packages
    print("\n📦 Checking Packages...")
    if check_requirements():
        print("✅ All required packages installed")
    else:
        print("❌ Some packages missing")
    
    # Check environment
    print("\n🔑 Checking Environment...")
    if check_env_file():
        print("✅ Environment file OK")
    else:
        print("❌ Environment setup needed")
    
    # Check modules
    print("\n📁 Checking Modules...")
    modules = get_available_modules()
    print(f"✅ Found {len(modules)} modules:")
    for num, module_dir, title in modules:
        print(f"   {num}. {title}")
    
    # Check web hub
    print("\n🌐 Checking Web Hub...")
    if Path('index.html').exists():
        print("✅ Web hub available")
    else:
        print("❌ Web hub missing")
    
    print("\n" + "="*40)
    print("🎯 Setup Check Complete!")

def main():
    """Main launcher function"""
    print("🚀 LangChain Practice Hub")
    print("🔧 Initializing...")
    
    # Quick environment check
    if not Path('.env').exists():
        print("\n⚠️  Warning: .env file not found!")
        print("   Some modules may not work without API keys.")
        print("   Create .env file with: GOOGLE_API_KEY=your_key")
    
    # Interactive menu loop
    try:
        while True:
            if not show_menu():
                break
            time.sleep(1)  # Brief pause between operations
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
