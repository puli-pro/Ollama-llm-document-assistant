#!/usr/bin/env python3
"""
Test script to verify installation of SASTHA MOBILE Inventory Assistant
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name, description=""):
    """Test if a module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {module_name} {description}")
        return True
    except ImportError as e:
        print(f"❌ {module_name} {description} - {e}")
        return False

def test_optional_import(module_name, description=""):
    """Test if an optional module can be imported"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {module_name} {description}")
        return True
    except ImportError:
        print(f"⚠️  {module_name} {description} - Optional module missing")
        return False

def test_file_access():
    """Test if required files exist"""
    required_files = [
        "config.py",
        "enhanced_app.py",
        "requirements.txt",
        "example_inventory.csv"
    ]
    
    all_good = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - File missing")
            all_good = False
    
    return all_good

def test_directory_access():
    """Test if required directories exist or can be created"""
    required_dirs = ["uploads", "uploaded_documents", "templates", "logs"]
    
    all_good = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✅ {dir_path}/")
        else:
            try:
                path.mkdir(exist_ok=True)
                print(f"✅ {dir_path}/ (created)")
            except Exception as e:
                print(f"❌ {dir_path}/ - Cannot create: {e}")
                all_good = False
    
    return all_good

def test_basic_functionality():
    """Test basic functionality"""
    print("\nTesting basic functionality...")
    
    # Test pandas
    try:
        import pandas as pd
        df = pd.DataFrame({'test': [1, 2, 3]})
        print("✅ Pandas DataFrame creation works")
    except Exception as e:
        print(f"❌ Pandas functionality failed: {e}")
        return False
    
    # Test requests
    try:
        import requests
        # Don't actually make a request, just test import
        print("✅ Requests module available")
    except Exception as e:
        print(f"❌ Requests functionality failed: {e}")
        return False
    
    # Test openpyxl
    try:
        import openpyxl
        print("✅ OpenPyXL module available")
    except Exception as e:
        print(f"❌ OpenPyXL functionality failed: {e}")
        return False
    
    return True

def test_ollama_connection():
    """Test Ollama connection"""
    print("\nTesting Ollama connection...")
    
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server is running")
            return True
        else:
            print("⚠️  Ollama server responded but with error")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Ollama server is not running")
        print("   Start Ollama with: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Ollama connection test failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("SASTHA MOBILE Inventory Assistant - Installation Test")
    print("=" * 60)
    print()
    
    # Test Python version
    print(f"Python version: {sys.version}")
    if sys.version_info >= (3, 7):
        print("✅ Python version is compatible")
    else:
        print("❌ Python version is too old (need 3.7+)")
        return False
    
    print("\nTesting required modules...")
    required_modules = [
        ("numpy", ""),
        ("pandas", ""),
        ("requests", ""),
        ("openpyxl", ""),
        ("flask", ""),
        ("werkzeug", "")
    ]
    
    required_ok = True
    for module, desc in required_modules:
        if not test_import(module, desc):
            required_ok = False
    
    print("\nTesting optional modules...")
    optional_modules = [
        ("pypdf", "(PDF processing)"),
        ("docx", "(DOCX processing)"),
        ("bs4", "(Web scraping)"),
        ("lxml", "(XML/HTML parsing)")
    ]
    
    for module, desc in optional_modules:
        test_optional_import(module, desc)
    
    print("\nTesting file access...")
    files_ok = test_file_access()
    
    print("\nTesting directory access...")
    dirs_ok = test_directory_access()
    
    print("\nTesting basic functionality...")
    func_ok = test_basic_functionality()
    
    print("\nTesting Ollama connection...")
    ollama_ok = test_ollama_connection()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    if required_ok and files_ok and dirs_ok and func_ok:
        print("✅ Basic installation is working!")
        print("   You can run the original app with: python code.py")
        
        if ollama_ok:
            print("✅ Ollama is working!")
            print("   You can run the enhanced app with: python enhanced_app.py")
        else:
            print("⚠️  Ollama is not available")
            print("   Install Ollama from https://ollama.ai")
            print("   Then run: ollama serve")
            print("   And install model: ollama pull llama3")
        
        print("\n🎉 Installation test completed successfully!")
        return True
    else:
        print("❌ Some tests failed")
        print("\nTroubleshooting:")
        print("1. Check the error messages above")
        print("2. Try running: pip install -r requirements.txt")
        print("3. See OFFLINE_INSTALL.md for alternative methods")
        print("4. You can still use the original app: python code.py")
        return False

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error during testing: {e}")
        sys.exit(1) 