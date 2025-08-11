#!/usr/bin/env python3
"""
LangChain Practice Setup Script
Installs dependencies for all projects and creates .env file
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}: {e}")
        print(f"Error output: {e.stderr}")
        return False

def setup_project(project_path):
    """Setup individual project"""
    project_name = os.path.basename(project_path)
    print(f"\n📁 Setting up {project_name}...")
    
    # Check if requirements.txt exists
    requirements_file = os.path.join(project_path, "requirements.txt")
    if not os.path.exists(requirements_file):
        print(f"⚠️ No requirements.txt found in {project_name}")
        return False
    
    # Install requirements
    install_cmd = f"pip install -r {requirements_file}"
    return run_command(install_cmd, f"Installing dependencies for {project_name}")

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = ".env"
    env_example = ".env.example"
    
    if os.path.exists(env_file):
        print("✅ .env file already exists")
        return True
    
    if os.path.exists(env_example):
        print("📋 Creating .env file from template...")
        try:
            with open(env_example, 'r') as source:
                content = source.read()
            
            with open(env_file, 'w') as target:
                target.write(content)
            
            print("✅ .env file created successfully")
            print("⚠️ Please edit .env file and add your actual API keys")
            return True
        except Exception as e:
            print(f"❌ Error creating .env file: {e}")
            return False
    else:
        print("⚠️ No .env.example template found")
        return False

def main():
    """Main setup function"""
    print("🚀 LangChain Practice Projects Setup")
    print("=" * 50)
    
    # Check if Python is available
    try:
        python_version = sys.version_info
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro} detected")
    except Exception as e:
        print(f"❌ Python check failed: {e}")
        return
    
    # Create .env file
    create_env_file()
    
    # Find all project directories
    projects = []
    for item in os.listdir("."):
        if os.path.isdir(item) and item.startswith(("01-", "02-", "03-", "04-", "05-", "06-", "07-", "08-", "09-")):
            projects.append(item)
    
    projects.sort()
    
    if not projects:
        print("❌ No project directories found")
        return
    
    print(f"\n📚 Found {len(projects)} projects:")
    for project in projects:
        print(f"  - {project}")
    
    # Setup each project
    successful_setups = 0
    failed_setups = 0
    
    for project in projects:
        if setup_project(project):
            successful_setups += 1
        else:
            failed_setups += 1
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Setup Summary:")
    print(f"✅ Successful setups: {successful_setups}")
    print(f"❌ Failed setups: {failed_setups}")
    
    if failed_setups == 0:
        print("\n🎉 All projects set up successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file with your actual API keys")
        print("2. Navigate to any project directory")
        print("3. Run: python app.py")
        print("4. Open the provided URL in your browser")
    else:
        print("\n⚠️ Some projects failed to set up. Check the error messages above.")
    
    print("\n🔗 Project URLs:")
    for i, project in enumerate(projects, 1):
        port = 7859 + i
        print(f"  {project}: http://127.0.0.1:{port}")

if __name__ == "__main__":
    main()
