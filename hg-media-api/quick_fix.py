#!/usr/bin/env python3
"""
Quick fix script to create all necessary files and directories
This will create the minimal structure needed to run the API
"""

import os
from pathlib import Path

def create_structure_and_files():
    """Create complete project structure with all files"""
    
    # Create directories
    directories = ["config", "services", "models", "utils", "routers"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        # Create __init__.py in each directory
        init_file = Path(directory) / "__init__.py"
        init_file.touch()
    
    # Create root __init__.py
    Path("__init__.py").touch()
    
    print("✅ Created all directories and __init__.py files")
    
    # Create requirements.txt if not exists
    if not os.path.exists("requirements.txt"):
        requirements_content = """fastapi==0.104.1
uvicorn[standard]==0.24.0
httpx==0.25.2
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
python-dotenv==1.0.0
typing-extensions==4.8.0

# Development dependencies
pytest==7.4.3
pytest-asyncio==0.21.1
black==23.11.0
flake8==6.1.0"""
        
        with open("requirements.txt", "w") as f:
            f.write(requirements_content)
        print("✅ Created requirements.txt")
    
    # Create .env.example if not exists
    if not os.path.exists(".env.example"):
        env_content = """# Environment Configuration
ENVIRONMENT=development

# Development URLs (default)
AUTH_URL=https://accounts.hgmedia.app
STOCK_API_URL=https://stock-api.hgmedia.app
EDITING_API_URL=https://bientap.hg.media

# Development Credentials (default)
CLIENT_ID=ai-client
CLIENT_SECRET=3944a3bd-ce0e-5406-05af-300c0d8469fb
SCOPE=ai-integration-scope

# API Settings
TIMEOUT_SECONDS=30
MAX_RETRIES=3
PAGE_SIZE=100"""
        
        with open(".env.example", "w") as f:
            f.write(env_content)
        print("✅ Created .env.example")
    
    # List files that need to be created manually
    manual_files = [
        ("main.py", "Main FastAPI application - copy from main_py artifact"),
        ("config/settings.py", "Settings configuration - copy from settings_py artifact"),
        ("services/auth_service.py", "Auth service - copy from auth_service_py artifact"),
        ("services/stock_service.py", "Stock service - copy from stock_service_py artifact"),
        ("services/editing_service.py", "Editing service - copy from editing_service_py artifact"),
        ("models/schemas.py", "Pydantic models - copy from schemas_py artifact"),
        ("utils/link_parser.py", "Link parser - copy from link_parser_py artifact"),
        ("routers/api_router.py", "API router - copy from api_router_py artifact")
    ]
    
    print("\n📋 Files you need to create manually:")
    print("=" * 60)
    
    for file_path, description in manual_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path} - {description}")
        else:
            print(f"❌ {file_path} - {description}")
    
    print("\n🔧 Quick commands to create the missing files:")
    print("Copy the code from each artifact I provided earlier into these files.")

if __name__ == "__main__":
    print("🛠️  Quick Fix for HG Media API")
    print("=" * 40)
    create_structure_and_files()
    print("\n🎯 After creating all files, run: python main.py")