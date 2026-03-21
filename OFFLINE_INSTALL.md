# Offline Installation Guide

If you're experiencing network connectivity issues, here are alternative installation methods:

## Method 1: Individual Package Installation

Try installing packages one by one to identify which ones are causing issues:

```bash
# Core packages
pip install numpy
pip install pandas
pip install requests
pip install openpyxl

# Web framework
pip install flask
pip install werkzeug

# Document processing
pip install pypdf
pip install python-docx

# Web scraping
pip install beautifulsoup4
pip install lxml
```

## Method 2: Using Conda (Alternative Package Manager)

If pip continues to fail, try using conda:

```bash
# Install conda if you don't have it
# Download from: https://docs.conda.io/en/latest/miniconda.html

# Install packages with conda
conda install numpy pandas requests
conda install -c conda-forge openpyxl
conda install -c conda-forge flask
conda install -c conda-forge pypdf python-docx
conda install -c conda-forge beautifulsoup4 lxml
```

## Method 3: Manual Wheel Installation

1. **Download wheel files manually:**
   - Visit https://pypi.org/
   - Search for each package
   - Download the appropriate wheel file for your Python version and OS

2. **Install from wheel files:**
   ```bash
   pip install numpy-1.24.3-cp39-cp39-win_amd64.whl
   pip install pandas-2.0.3-cp39-cp39-win_amd64.whl
   # ... continue for other packages
   ```

## Method 4: Minimal Installation

If you only need basic functionality, install only the essential packages:

```bash
# Minimal requirements for basic functionality
pip install pandas
pip install requests
pip install openpyxl
```

Then modify the code to handle missing optional dependencies gracefully.

## Method 5: Network Troubleshooting

### Check Your Connection
```bash
# Test basic connectivity
ping pypi.org

# Test DNS resolution
nslookup pypi.org
```

### Try Different Networks
- Use mobile hotspot
- Try different WiFi network
- Disable VPN temporarily

### Configure pip for your network
```bash
# Use a different index
pip install -i https://pypi.org/simple/ package_name

# Use trusted hosts
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org package_name

# Increase timeout
pip install --timeout 60 package_name
```

## Method 6: Use a Different Python Environment

### Virtual Environment
```bash
# Create new virtual environment
python -m venv inventory_env

# Activate (Windows)
inventory_env\Scripts\activate

# Activate (macOS/Linux)
source inventory_env/bin/activate

# Install packages in clean environment
pip install -r requirements.txt
```

### Anaconda Environment
```bash
# Create conda environment
conda create -n inventory python=3.9

# Activate environment
conda activate inventory

# Install packages
conda install numpy pandas requests
```

## Method 7: Minimal Working Version

If all else fails, you can run a minimal version with only the original functionality:

```bash
# Install only the original requirements
pip install pandas
pip install requests
pip install openpyxl

# Run the original app
python code.py
```

## Testing Installation

After installation, test if everything works:

```python
# Test script
import pandas as pd
import requests
import openpyxl

print("✅ Basic packages imported successfully")

# Test optional packages
try:
    import pypdf
    print("✅ PDF processing available")
except ImportError:
    print("⚠️  PDF processing not available")

try:
    from docx import Document
    print("✅ DOCX processing available")
except ImportError:
    print("⚠️  DOCX processing not available")

try:
    from bs4 import BeautifulSoup
    print("✅ Web scraping available")
except ImportError:
    print("⚠️  Web scraping not available")

print("\nInstallation test completed!")
```

## Getting Help

If you continue to experience issues:

1. **Check your Python version**: `python --version`
2. **Check your pip version**: `pip --version`
3. **Check your network**: Try accessing https://pypi.org in your browser
4. **Try a different computer/network**
5. **Contact your IT department** if you're on a corporate network

## Alternative: Use the Original App

If you can't install the enhanced dependencies, you can still use the original app:

```bash
# Install only original requirements
pip install pandas requests openpyxl

# Run original app
python code.py
```

The original app provides basic inventory management functionality without the advanced features.

---

**Note**: The enhanced features (document processing, URL fetching, etc.) require the additional packages. If you can't install them, you'll still have a fully functional inventory management system with the original features. 