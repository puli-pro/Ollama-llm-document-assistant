#!/usr/bin/env python3
"""
Installation script for SASTHA MOBILE Inventory Assistant v2.0
Checks dependencies and sets up the environment
"""

import sys
import subprocess
import os
import platform
from pathlib import Path

def print_header():
    """Print installation header"""
    print("=" * 60)
    print("SASTHA MOBILE Inventory Assistant v2.0 - Installation")
    print("=" * 60)
    print()

def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print(f"❌ Python {version.major}.{version.minor} is not supported.")
        print("   Please install Python 3.7 or higher.")
        return False
    else:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible.")
        return True

def check_pip():
    """Check if pip is available"""
    print("Checking pip...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      capture_output=True, check=True)
        print("✅ pip is available.")
        return True
    except subprocess.CalledProcessError:
        print("❌ pip is not available.")
        print("   Please install pip first.")
        return False

def install_dependencies():
    """Install required dependencies with network error handling"""
    print("Installing dependencies...")
    
    # Read requirements
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ requirements.txt not found.")
        return False
    
    # Try different installation methods
    installation_methods = [
        # Method 1: Standard installation with increased timeout
        [sys.executable, "-m", "pip", "install", "--timeout", "60", "-r", "requirements.txt"],
        
        # Method 2: Installation with trusted host
        [sys.executable, "-m", "pip", "install", "--trusted-host", "pypi.org", "--trusted-host", "files.pythonhosted.org", "-r", "requirements.txt"],
        
        # Method 3: Installation with different index
        [sys.executable, "-m", "pip", "install", "-i", "https://pypi.org/simple/", "-r", "requirements.txt"],
        
        # Method 4: Installation with user flag
        [sys.executable, "-m", "pip", "install", "--user", "-r", "requirements.txt"]
    ]
    
    for i, method in enumerate(installation_methods, 1):
        print(f"Trying installation method {i}...")
        try:
            subprocess.run(method, check=True, timeout=300)  # 5 minute timeout
            print("✅ Dependencies installed successfully.")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Method {i} failed: {e}")
            continue
        except subprocess.TimeoutExpired:
            print(f"❌ Method {i} timed out.")
            continue
    
    # If all methods fail, provide manual instructions
    print("\n❌ All automatic installation methods failed.")
    print("This is likely due to network connectivity issues.")
    print("\nManual installation options:")
    print("1. Check your internet connection")
    print("2. Try using a different network (mobile hotspot)")
    print("3. Install packages individually:")
    print("   pip install numpy pandas requests openpyxl")
    print("   pip install flask werkzeug pypdf python-docx")
    print("   pip install beautifulsoup4 lxml")
    print("4. Use offline installation (download wheels)")
    
    return False

def check_ollama():
    """Check if Ollama is installed and running"""
    print("Checking Ollama...")
    
    # Check if ollama command is available
    try:
        result = subprocess.run(["ollama", "--version"], 
                               capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Ollama is installed: {result.stdout.strip()}")
            
            # Check if Ollama is running
            try:
                import requests
                response = requests.get("http://localhost:11434/api/tags", timeout=5)
                if response.status_code == 200:
                    print("✅ Ollama server is running.")
                    return True
                else:
                    print("⚠️  Ollama is installed but server is not responding.")
                    return False
            except Exception:
                print("⚠️  Ollama is installed but server is not running.")
                print("   Start Ollama with: ollama serve")
                return False
        else:
            print("❌ Ollama is not installed or not working properly.")
            return False
    except FileNotFoundError:
        print("❌ Ollama is not installed.")
        print("   Please install Ollama from https://ollama.ai")
        return False

def install_llama_model():
    """Install the default LLM model"""
    print("Installing LLM model (llama3)...")
    
    try:
        subprocess.run(["ollama", "pull", "llama3"], check=True)
        print("✅ llama3 model installed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install llama3 model: {e}")
        print("   You can install it manually with: ollama pull llama3")
        return False

def create_directories():
    """Create necessary directories"""
    print("Creating directories...")
    
    directories = ["uploads", "uploaded_documents", "templates", "logs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    required_modules = [
        "pandas",
        "numpy", 
        "requests",
        "openpyxl",
        "flask",
        "werkzeug"
    ]
    
    # Optional modules (with warnings)
    optional_modules = [
        ("pypdf", "PDF processing"),
        ("docx", "DOCX processing"),
        ("bs4", "Web scraping")
    ]
    
    all_good = True
    
    # Test required modules
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - Required module missing")
            all_good = False
    
    # Test optional modules
    for module, description in optional_modules:
        try:
            __import__(module)
            print(f"✅ {module} ({description})")
        except ImportError:
            print(f"⚠️  {module} ({description}) - Optional module missing")
    
    return all_good

def print_network_troubleshooting():
    """Print network troubleshooting tips"""
    print("\n" + "=" * 60)
    print("🌐 Network Troubleshooting")
    print("=" * 60)
    print()
    print("If you're experiencing network issues:")
    print()
    print("1. Check your internet connection")
    print("2. Try using a different network (mobile hotspot)")
    print("3. Disable VPN if you're using one")
    print("4. Try using a different DNS server")
    print("5. Install packages individually:")
    print("   pip install numpy")
    print("   pip install pandas")
    print("   pip install requests")
    print("   pip install openpyxl")
    print("   pip install flask")
    print("   pip install werkzeug")
    print("   pip install pypdf")
    print("   pip install python-docx")
    print("   pip install beautifulsoup4")
    print("   pip install lxml")
    print()
    print("6. Alternative: Use conda instead of pip")
    print("   conda install numpy pandas requests")
    print()
    print("7. Check your firewall/proxy settings")
    print()

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "=" * 60)
    print("🎉 Installation completed!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Start Ollama server: ollama serve")
    print("2. Run the application:")
    print("   - Enhanced version: python enhanced_app.py")
    print("   - Web version: python app.py")
    print("   - Original version: python code.py")
    print()
    print("For help and documentation, see README.md")
    print()

def main():
    """Main installation function"""
    print_header()
    
    # Check system requirements
    if not check_python_version():
        return False
    
    if not check_pip():
        return False
    
    # Install dependencies
    dependencies_ok = install_dependencies()
    
    # Create directories
    create_directories()
    
    # Test imports
    imports_ok = test_imports()
    
    if not dependencies_ok or not imports_ok:
        print_network_troubleshooting()
        return False
    
    # Check Ollama
    ollama_ok = check_ollama()
    
    if ollama_ok:
        # Install model
        install_llama_model()
    else:
        print("\n⚠️  Ollama is not available.")
        print("   Install Ollama from https://ollama.ai")
        print("   Then run: ollama serve")
        print("   And install model: ollama pull llama3")
    
    print_next_steps()
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nInstallation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1) 