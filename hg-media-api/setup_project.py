#!/usr/bin/env python3
"""
Auto setup script for HG Media API Integration project
Run this script to create all necessary directories and __init__.py files
"""

import os
import sys
from pathlib import Path

def create_project_structure():
    """Create the complete project structure"""
    
    # Define directory structure
    directories = [
        "config",
        "services", 
        "models",
        "utils",
        "routers"
    ]
    
    # Create directories
    print("📁 Creating project directories...")
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"   ✅ Created: {directory}/")
    
    # Create __init__.py files
    print("\n🐍 Creating Python package files...")
    init_files = [
        "__init__.py",
        "config/__init__.py",
        "services/__init__.py", 
        "models/__init__.py",
        "utils/__init__.py",
        "routers/__init__.py"
    ]
    
    for init_file in init_files:
        Path(init_file).touch()
        print(f"   ✅ Created: {init_file}")
    
    print("\n🎉 Project structure created successfully!")
    print("\nNext steps:")
    print("1. Copy all the code files from artifacts into their respective directories")
    print("2. Run: pip install -r requirements.txt")
    print("3. Copy .env.example to .env")
    print("4. Run: python main.py")

def check_required_files():
    """Check which files are missing"""
    
    required_files = {
        "main.py": "Main FastAPI application",
        "requirements.txt": "Python dependencies",
        "config/settings.py": "Configuration settings",
        "services/auth_service.py": "Authentication service",
        "services/stock_service.py": "Stock API service", 
        "services/editing_service.py": "Editing System service",
        "models/schemas.py": "Pydantic models",
        "utils/link_parser.py": "Stock link parser utility",
        "routers/api_router.py": "API endpoints router",
        ".env.example": "Environment variables template"
    }
    
    print("🔍 Checking required files...")
    missing_files = []
    
    for file_path, description in required_files.items():
        if os.path.exists(file_path):
            print(f"   ✅ {file_path} - {description}")
        else:
            print(f"   ❌ {file_path} - {description} (MISSING)")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️  {len(missing_files)} files are missing!")
        print("You need to create these files with the code from the artifacts.")
        return False
    else:
        print("\n🎉 All required files are present!")
        return True

def create_minimal_init_files():
    """Create __init__.py files with minimal content"""
    
    init_contents = {
        "__init__.py": '"""HG Media API Integration Package"""',
        "config/__init__.py": '"""Configuration package"""',
        "services/__init__.py": '"""Services package"""',
        "models/__init__.py": '"""Data models package"""', 
        "utils/__init__.py": '"""Utilities package"""',
        "routers/__init__.py": '"""API routers package"""'
    }
    
    print("📝 Creating __init__.py files with content...")
    for file_path, content in init_contents.items():
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content + '\n')
        print(f"   ✅ {file_path}")

def main():
    """Main setup function"""
    print("🚀 HG Media API Integration - Project Setup")
    print("=" * 50)
    
    # Create directory structure
    create_project_structure()
    
    # Create init files with content
    create_minimal_init_files()
    
    print("\n" + "=" * 50)
    
    # Check for required files
    all_files_present = check_required_files()
    
    if not all_files_present:
        print("\n📋 Manual steps required:")
        print("1. Copy the code from each artifact into the corresponding file")
        print("2. Make sure all files are in the correct directories")
        print("3. Run this script again to verify")
    else:
        print("\n🎯 Ready to run!")
        print("Execute: python main.py")

if __name__ == "__main__":
    main()