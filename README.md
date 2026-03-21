# SASTHA MOBILE Inventory Assistant v2.0

A comprehensive inventory management application for mobile accessories with AI-powered analysis, document processing, and URL content integration.

## 🚀 Features

### Core Features
- **Multi-format Support**: Load inventory from Excel (.xlsx, .xls) and CSV files
- **Document Processing**: Extract text from PDF, DOCX, and TXT files
- **URL Integration**: Automatically fetch and analyze content from URLs found in data
- **AI-Powered Analysis**: Query inventory using local LLM (Ollama) with natural language
- **Data Cleaning**: Automatic data preprocessing and standardization
- **Context Management**: Smart filtering to handle large datasets efficiently

### UI/UX Improvements
- **Tabbed Interface**: Organized workflow with separate tabs for inventory, documents, and reports
- **Treeview Display**: Better data visualization with sortable columns
- **Progress Indicators**: Loading bars and status updates during operations
- **Copy to Clipboard**: One-click copying of LLM responses
- **Predefined Queries**: Quick access to common inventory questions

### Automation Features
- **Predefined Reports**: Low stock, total value, category summaries
- **Data Export**: Save processed data back to CSV format
- **Async Operations**: Non-blocking UI during LLM queries and URL fetching
- **Structured Output**: JSON, CSV, and table format responses from LLM

## 📋 Requirements

### System Requirements
- Python 3.10 or higher (recommended)
- Windows 10/11, macOS, or Linux
- Ollama installed and running locally (for LLM functionality)
- Node.js 18 or higher (for React frontend)

### Python Dependencies
```
numpy
pandas
requests
openpyxl
flask
flask-cors
werkzeug
PyPDF2
python-docx
beautifulsoup4
lxml
matplotlib
fpdf
```

## 🛠️ Installation

### 1. Clone or Download the Project
```bash
git clone <repository-url>
cd sastha-mobile-inventory
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Ollama (for LLM functionality)
Visit [Ollama.ai](https://ollama.ai) and follow the installation instructions for your platform.

### 5. Download LLM Model
```bash
ollama pull llama3
```

## Quick Start (Web App)

This project includes:
- Flask backend API on port 5000
- React + Vite frontend on port 8080
- Ollama local LLM server on port 11434

Start each service in a separate terminal.

### Terminal 1 - Ollama
```powershell
ollama serve
```

If the model is not downloaded yet:

```powershell
ollama pull llama3
ollama list
```

### Terminal 2 - Backend (Flask)
```powershell
cd <project-root>
python -m venv venv
./venv/Scripts/python.exe -m pip install --upgrade pip setuptools wheel
./venv/Scripts/python.exe -m pip install -r requirements.txt
./venv/Scripts/python.exe app.py
```

### Terminal 3 - Frontend (Vite)
```powershell
cd <project-root>/bring-answer-now-main
npm install
npm run dev
```

Open the frontend at:
- http://localhost:8080

Backend health endpoint:
- http://127.0.0.1:5000/

## One-Time Setup vs Daily Run

### One-time setup
```powershell
python -m venv venv
./venv/Scripts/python.exe -m pip install -r requirements.txt
cd bring-answer-now-main
npm install
ollama pull llama3
```

### Daily run
```powershell
# Terminal 1
ollama serve

# Terminal 2
cd <project-root>
./venv/Scripts/python.exe app.py

# Terminal 3
cd <project-root>/bring-answer-now-main
npm run dev
```

## 🚀 Usage

### Starting the Application

#### Option 1: Enhanced Tkinter App (Recommended)
```bash
python enhanced_app.py
```

#### Option 2: Flask Web App
```bash
python app.py
```
Then open http://localhost:5000 in your browser.

#### Option 3: Original Tkinter App
```bash
python code.py
```

### Basic Workflow

1. **Load Inventory Data**
   - Click "📁 Load Inventory" to select Excel or CSV file
   - Data will be automatically cleaned and processed
   - Preview data in the treeview display

2. **Load Documents (Optional)**
   - Click "📄 Load Document" to add PDF, DOCX, or TXT files
   - Extracted text and URLs will be available for LLM queries

3. **Ask Questions**
   - Use predefined query buttons for common questions
   - Or type custom questions in the text field
   - Click "🤖 Ask LLM" to get AI-powered answers

4. **Generate Reports**
   - Switch to the Reports tab
   - Generate low stock reports, value summaries, etc.
   - Export data to CSV format

## 📊 Supported File Formats

### Inventory Data
- **Excel**: .xlsx, .xls
- **CSV**: .csv (UTF-8 encoding recommended)

### Documents
- **PDF**: .pdf (text extraction)
- **Word**: .docx (text and table extraction)
- **Text**: .txt (plain text)

## 🤖 LLM Integration

### Supported Models
- **llama3**: Default model (recommended)
- **llama2**: Alternative option
- **mistral**: Fast and efficient
- **codellama**: Good for structured output

### Model Installation
```bash
# Install llama3 (default)
ollama pull llama3

# Or install alternative models
ollama pull llama2
ollama pull mistral
```

### Configuration
Edit `config.py` to customize:
- LLM model name
- API timeout settings
- Context window limits
- UI appearance

## 🔧 Configuration

### LLM Settings (`config.py`)
```python
LLM_API_URL = "http://localhost:11434/api/generate"
LLM_MODEL = "llama3"
LLM_TIMEOUT = 180  # seconds
LLM_MAX_TOKENS = 4000
```

### Data Processing Settings
```python
MAX_CONTEXT_ROWS = 100  # Maximum rows sent to LLM
DATA_CLEANING_ENABLED = True
MAX_PREVIEW_ROWS = 10
```

### UI Settings
```python
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FONT_FAMILY = "Arial"
```

## 📈 Features in Detail

### Document Processing
- **PDF Extraction**: Uses pypdf for text extraction
- **DOCX Processing**: Extracts text and tables from Word documents
- **URL Detection**: Automatically finds URLs in document content
- **Content Integration**: Document text is included in LLM prompts

### URL Content Fetching
- **HTML Processing**: Extracts text from web pages
- **PDF Downloads**: Processes PDFs from URLs
- **Rate Limiting**: Respectful web scraping with delays
- **Content Summarization**: Summarizes fetched content for LLM

### Data Cleaning
- **Column Standardization**: Normalizes column names
- **Data Type Conversion**: Automatic type detection and conversion
- **Missing Value Handling**: Intelligent filling of missing data
- **Product Name Standardization**: LLM-assisted name cleaning

### Context Management
- **Smart Filtering**: Sends only relevant data to LLM
- **Query Analysis**: Determines relevant columns based on question
- **Row Limiting**: Prevents context window overflow
- **Priority Sorting**: Shows most relevant items first

## 🐛 Troubleshooting

### Common Issues

#### LLM Connection Failed
```
Error: Could not connect to Ollama server
```
**Solution**: Ensure Ollama is running
```bash
# Start Ollama
ollama serve

# Test connection
ollama list
```

If you see a 404 from http://localhost:11434/api/generate, the model may not be available yet.

```bash
ollama pull llama3
ollama list
```

#### Missing Dependencies
```
ImportError: No module named 'flask'
```
**Solution**: Install missing packages
```bash
./venv/Scripts/python.exe -m pip install -r requirements.txt
```

#### npm ENOENT Could not read package.json
This happens if you run npm commands from the project root instead of the frontend folder.

Use:

```bash
cd bring-answer-now-main
npm run dev
```

#### Virtual environment activation issues on PowerShell
If activation script is blocked or missing, run Python directly from venv:

```bash
./venv/Scripts/python.exe app.py
```

#### File Loading Errors
```
Error: Unsupported file format
```
**Solution**: Check file format and encoding
- Use UTF-8 encoding for CSV files
- Ensure Excel files are not password-protected
- Verify file is not corrupted

#### Memory Issues with Large Files
**Solution**: Adjust settings in `config.py`
```python
MAX_CONTEXT_ROWS = 50  # Reduce for large datasets
MAX_PREVIEW_ROWS = 5   # Reduce preview size
```

### Performance Tips

1. **Large Datasets**: Use context filtering to reduce LLM input size
2. **Multiple Documents**: Process documents one at a time
3. **URL Fetching**: Limit number of URLs to prevent timeouts
4. **Memory Usage**: Close and restart app for very large files

## 🔄 Migration from v1.0

### For Existing Users
1. Backup your current data files
2. Install new dependencies: `pip install -r requirements.txt`
3. Update configuration in `config.py` if needed
4. Use `enhanced_app.py` for the new interface

### Breaking Changes
- New file structure with modular components
- Enhanced UI with tabbed interface
- Additional dependencies required
- Configuration moved to `config.py`

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Make changes and test thoroughly
4. Submit pull request with detailed description

### Code Style
- Follow PEP 8 guidelines
- Add type hints for new functions
- Include docstrings for all classes and methods
- Update requirements.txt for new dependencies

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Ollama**: For providing the local LLM infrastructure
- **Pandas**: For powerful data manipulation capabilities
- **Tkinter**: For the GUI framework
- **BeautifulSoup**: For web content parsing

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the logs in `logs/inventory_assistant.log`
3. Open an issue on the project repository
4. Contact the development team

---

**Version**: 2.0.0  
**Last Updated**: December 2024  
**Compatibility**: Python 3.7+, Windows/macOS/Linux 