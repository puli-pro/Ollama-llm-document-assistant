"""
Configuration file for SASTHA MOBILE Inventory Assistant
Centralizes all settings and makes the app more maintainable
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Application Settings
APP_NAME = "SASTHA MOBILE Inventory Assistant"
APP_VERSION = "2.0.0"

# File Paths
BASE_DIR = Path(__file__).parent
UPLOADS_DIR = BASE_DIR / "uploads"
DOCUMENTS_DIR = BASE_DIR / "uploaded_documents"
TEMPLATES_DIR = BASE_DIR / "templates"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
for directory in [UPLOADS_DIR, DOCUMENTS_DIR, TEMPLATES_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# LLM Provider Configuration
# Keep current Ollama architecture as default.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()  # ollama | openai

# Ollama settings (existing behavior)
LLM_API_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434/api/generate")
LLM_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# OpenAI settings (optional)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_API_URL = os.getenv("OPENAI_API_URL", "https://api.openai.com/v1/chat/completions")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "180"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "4000"))

# File Processing Settings
ALLOWED_INVENTORY_EXTENSIONS = {'.xlsx', '.xls', '.csv'}
ALLOWED_DOCUMENT_EXTENSIONS = {'.pdf', '.docx', '.txt'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Data Processing Settings
MAX_PREVIEW_ROWS = 10
MAX_CONTEXT_ROWS = 100  # Maximum rows to send to LLM
DATA_CLEANING_ENABLED = True

# UI Settings
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FONT_FAMILY = "Arial"
FONT_SIZE_SMALL = 9
FONT_SIZE_NORMAL = 10
FONT_SIZE_LARGE = 11

# Colors
COLORS = {
    'primary': '#4CAF50',
    'secondary': '#008CBA',
    'background': '#f0f0f0',
    'white': '#ffffff',
    'text': '#333333',
    'status': '#e0e0e0'
}

# Predefined Queries
PREDEFINED_QUERIES = {
    'low_stock': "Show me items with low stock (less than 10 units)",
    'top_selling': "What are the top 5 selling products?",
    'total_value': "Calculate the total inventory value",
    'old_stock': "Show me items that haven't been sold in the last 30 days",
    'category_summary': "Provide a summary by product category"
}

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "inventory_assistant.log"

# External API Settings (for URL fetching)
REQUEST_TIMEOUT = 30
MAX_URL_CONTENT_LENGTH = 1024 * 1024  # 1MB max content from URLs