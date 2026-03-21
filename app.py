from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from pathlib import Path
from typing import Optional

import pandas as pd
from werkzeug.utils import secure_filename

from document_processor import DocumentProcessor
from llm_client import LLMClient

app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

document_processor = DocumentProcessor()
llm_client = LLMClient()

# Create uploads folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def _latest_uploaded_file() -> Optional[Path]:
    """Return the most recently modified uploaded file, if any."""
    uploads_dir = Path(app.config['UPLOAD_FOLDER'])
    files = [p for p in uploads_dir.iterdir() if p.is_file()]
    if not files:
        return None
    return max(files, key=lambda p: p.stat().st_mtime)


def _extract_content_for_llm(file_path: Path) -> Optional[str]:
    """Extract text from supported files and create LLM-ready context."""
    suffix = file_path.suffix.lower()

    if suffix in {'.pdf', '.docx', '.txt'}:
        extracted = document_processor.extract_text_from_file(str(file_path))
        return extracted.strip() if extracted else None

    if suffix in {'.csv'}:
        df = pd.read_csv(file_path)
        return f"CSV Preview (first 100 rows):\n{df.head(100).to_string(index=False)}"

    if suffix in {'.xlsx', '.xls'}:
        df = pd.read_excel(file_path)
        return f"Spreadsheet Preview (first 100 rows):\n{df.head(100).to_string(index=False)}"

    return None


def _build_prompt(question: str, file_name: str, content: str) -> str:
    """Build a concise prompt with bounded context for the local LLM."""
    max_chars = 12000
    clipped_content = content[:max_chars]

    return (
        "You are a precise document analyst.\n"
        "Use only the provided document content.\n"
        "If the content is incomplete, mention that briefly.\n\n"
        f"Question: {question}\n"
        f"File: {file_name}\n\n"
        "Document content:\n"
        f"{clipped_content}\n\n"
        "Answer clearly with short headings and bullet points when useful."
    )


@app.route('/', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'message': 'Backend is running'})


@app.route('/upload', methods=['POST'])
def upload_file():
    if not request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files.get('file')
    if file is None:
        # Frontends sometimes send a different key; fallback to first uploaded file.
        file = next(iter(request.files.values()), None)

    if file is None:
        return jsonify({'error': 'No file part'}), 400

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filename = secure_filename(file.filename)
    if not filename:
        return jsonify({'error': 'Invalid filename'}), 400

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    return jsonify({'message': 'File uploaded successfully'})


@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json(silent=True)
    if not data or 'question' not in data:
        return jsonify({'error': 'No question provided'}), 400

    question = data['question'].strip()
    if not question:
        return jsonify({'error': 'Empty question'}), 400

    latest_file = _latest_uploaded_file()
    if latest_file is None:
        return jsonify({'error': 'No uploaded file found. Please upload a document first.'}), 400

    try:
        content = _extract_content_for_llm(latest_file)
    except Exception as exc:
        return jsonify({'error': f'Failed to read uploaded file: {str(exc)}'}), 500

    if not content:
        return jsonify({'error': f'Could not extract readable content from {latest_file.name}.'}), 400

    prompt = _build_prompt(question, latest_file.name, content)

    try:
        answer = llm_client.query(prompt)
    except Exception as exc:
        return jsonify({'error': f'LLM request failed: {str(exc)}'}), 500

    if not answer or not answer.strip():
        return jsonify({'error': 'LLM returned an empty response.'}), 500

    return jsonify({'answer': answer.strip(), 'source_file': latest_file.name})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)