"""
Enhanced SASTHA MOBILE Inventory Assistant
Version 2.0 with document processing, URL handling, and improved UI
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import pandas as pd
import os
import logging
import threading
import json
from pathlib import Path
from typing import Optional, Dict, List
import re
import requests
from PyPDF2 import PdfReader
from docx import Document
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from fpdf import FPDF

# Import our custom modules
from config import *
from document_processor import DocumentProcessor
from url_fetcher import URLFetcher
from data_processor import DataProcessor
from llm_client import LLMClient

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class EnhancedInventoryApp:
    """
    Enhanced Tkinter application for managing mobile accessory inventory.
    Supports document processing, URL handling, and improved UI.
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        
        # Initialize components
        self.df = None
        self.document_processor = DocumentProcessor()
        self.url_fetcher = URLFetcher()
        self.llm_client = LLMClient()
        self.data_processor = DataProcessor(self.llm_client)
        
        # Document content storage
        self.document_content = ""
        self.document_urls = []
        
        # Setup UI
        self.setup_ui()
        self.setup_logging()
        
        # Test LLM connection
        self.test_llm_connection()
    
    def setup_ui(self):
        """Setup the enhanced user interface"""
        # Configure main window
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(True, True)
        self.root.configure(bg=COLORS['background'])
        
        # Create main container
        main_container = tk.Frame(self.root, bg=COLORS['background'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create notebook for tabbed interface
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.setup_inventory_tab()
        self.setup_documents_tab()
        self.setup_reports_tab()
        self.setup_dashboard_tab() # Added dashboard tab
        
        # Status bar
        self.setup_status_bar()
    
    def setup_inventory_tab(self):
        """Setup the inventory management tab"""
        inventory_frame = tk.Frame(self.notebook, bg=COLORS['white'])
        self.notebook.add(inventory_frame, text="📊 Inventory")
        
        # File loading section
        file_frame = tk.LabelFrame(inventory_frame, text="1. Load Inventory Files", 
                                   bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # File upload buttons
        btn_frame = tk.Frame(file_frame, bg=COLORS['white'])
        btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.load_inventory_btn = tk.Button(btn_frame, text="📁 Load Files (Multi)", 
                                           command=self.load_files,
                                           bg=COLORS['primary'], fg="white",
                                           font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
        self.load_inventory_btn.pack(side=tk.LEFT, padx=5)
        self.add_tooltip(self.load_inventory_btn, "Upload one or more inventory or document files")
        
        # Add Clear File button
        clear_btn = tk.Button(btn_frame, text="🗑️ Clear Files", command=self.clear_file, bg="#e57373", fg="white", font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
        clear_btn.pack(side=tk.LEFT, padx=5)
        self.add_tooltip(clear_btn, "Clear all uploaded files and reset session")

        # Uploaded files list
        self.uploaded_files_listbox = tk.Listbox(file_frame, height=3, font=(FONT_FAMILY, FONT_SIZE_SMALL))
        self.uploaded_files_listbox.pack(fill=tk.X, padx=10, pady=2)

        # Export Q&A session buttons
        export_btn_frame = tk.Frame(file_frame, bg=COLORS['white'])
        export_btn_frame.pack(fill=tk.X, padx=10, pady=2)
        self.export_txt_btn = tk.Button(export_btn_frame, text="Export Q&A (Text)", command=self.export_qa_session, bg=COLORS['secondary'], fg="white", font=(FONT_FAMILY, FONT_SIZE_SMALL))
        self.export_txt_btn.pack(side=tk.LEFT, padx=5)
        self.export_pdf_btn = tk.Button(export_btn_frame, text="Export Q&A (PDF)", command=self.export_qa_session_pdf, bg=COLORS['secondary'], fg="white", font=(FONT_FAMILY, FONT_SIZE_SMALL))
        self.export_pdf_btn.pack(side=tk.LEFT, padx=5)
        self.add_tooltip(self.export_txt_btn, "Export your Q&A session as a text file")
        self.add_tooltip(self.export_pdf_btn, "Export your Q&A session as a PDF file")

        # Data preview section
        preview_frame = tk.LabelFrame(inventory_frame, text="2. Data Preview", 
                                      bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for data display
        self.tree_frame = tk.Frame(preview_frame, bg=COLORS['white'])
        self.tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.tree = ttk.Treeview(self.tree_frame)
        self.tree_scroll_y = ttk.Scrollbar(self.tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree_scroll_x = ttk.Scrollbar(self.tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=self.tree_scroll_y.set, xscrollcommand=self.tree_scroll_x.set)
        
        self.tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Question section
        question_frame = tk.LabelFrame(inventory_frame, text="3. Ask Questions", 
                                       bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        question_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Predefined query buttons
        query_btn_frame = tk.Frame(question_frame, bg=COLORS['white'])
        query_btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        for i, (query_key, query_text) in enumerate(PREDEFINED_QUERIES.items()):
            btn = tk.Button(query_btn_frame, text=query_text[:30] + "...", 
                           command=lambda k=query_key: self.use_predefined_query(k),
                           bg=COLORS['secondary'], fg="white",
                           font=(FONT_FAMILY, FONT_SIZE_SMALL))
            btn.grid(row=i//3, column=i%3, padx=5, pady=2, sticky="ew")
        
        # Custom question input
        question_input_frame = tk.Frame(question_frame, bg=COLORS['white'])
        question_input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(question_input_frame, text="Custom Question:", bg=COLORS['white'],
                 font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold")).pack(anchor=tk.W)
        
        self.question_entry = tk.Entry(question_input_frame, font=(FONT_FAMILY, FONT_SIZE_NORMAL))
        self.question_entry.pack(fill=tk.X, pady=2)
        
        # Ask button with progress
        self.ask_btn = tk.Button(question_input_frame, text="🤖 Ask LLM", 
                                 command=self.ask_question_async,
                                 state=tk.DISABLED, bg=COLORS['primary'], fg="white",
                                 font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
        self.ask_btn.pack(pady=5)
        self.add_tooltip(self.ask_btn, "Ask a question about the uploaded file")
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(question_input_frame, variable=self.progress_var, 
                                           mode='indeterminate')
        self.progress_bar.pack(fill=tk.X, pady=2)
        
        # Answer section
        answer_frame = tk.LabelFrame(inventory_frame, text="4. LLM Answer", 
                                     bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        answer_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Answer text area with copy button
        answer_text_frame = tk.Frame(answer_frame, bg=COLORS['white'])
        answer_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.answer_output = scrolledtext.ScrolledText(answer_text_frame, 
                                                       font=(FONT_FAMILY, FONT_SIZE_NORMAL),
                                                       wrap=tk.WORD)
        self.answer_output.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Copy button
        self.copy_btn = tk.Button(answer_text_frame, text="📋 Copy", 
                                  command=self.copy_to_clipboard,
                                  bg=COLORS['secondary'], fg="white",
                                  font=(FONT_FAMILY, FONT_SIZE_SMALL))
        self.copy_btn.pack(side=tk.RIGHT, padx=5)
    
    def setup_documents_tab(self):
        """Setup the documents tab"""
        documents_frame = tk.Frame(self.notebook, bg=COLORS['white'])
        self.notebook.add(documents_frame, text="📄 Documents")
        
        # Document processing section
        doc_frame = tk.LabelFrame(documents_frame, text="Document Processing", 
                                  bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        doc_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Document info
        info_frame = tk.Frame(doc_frame, bg=COLORS['white'])
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.doc_info_label = tk.Label(info_frame, text="No document loaded", 
                                       bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_NORMAL))
        self.doc_info_label.pack(anchor=tk.W)
        
        # Document content preview
        content_frame = tk.LabelFrame(doc_frame, text="Document Content", 
                                      bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.doc_content_text = scrolledtext.ScrolledText(content_frame, 
                                                          font=(FONT_FAMILY, FONT_SIZE_NORMAL),
                                                          wrap=tk.WORD)
        self.doc_content_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # URL section
        url_frame = tk.LabelFrame(doc_frame, text="Found URLs", 
                                  bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        url_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.url_listbox = tk.Listbox(url_frame, font=(FONT_FAMILY, FONT_SIZE_SMALL))
        self.url_listbox.pack(fill=tk.X, padx=10, pady=5)
        
        # Fetch URLs button
        self.fetch_urls_btn = tk.Button(url_frame, text="🌐 Fetch URL Content", 
                                        command=self.fetch_url_content,
                                        bg=COLORS['secondary'], fg="white",
                                        font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
        self.fetch_urls_btn.pack(pady=5)
    
    def setup_reports_tab(self):
        """Setup the reports tab"""
        reports_frame = tk.Frame(self.notebook, bg=COLORS['white'])
        self.notebook.add(reports_frame, text="📈 Reports")
        
        # Report generation section
        report_frame = tk.LabelFrame(reports_frame, text="Generate Reports", 
                                     bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        report_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Report buttons
        report_btn_frame = tk.Frame(report_frame, bg=COLORS['white'])
        report_btn_frame.pack(fill=tk.X, padx=10, pady=5)
        
        report_types = [
            ("Low Stock Report", "low_stock"),
            ("Total Value Report", "total_value"),
            ("Category Summary", "category_summary"),
            ("Export to CSV", "export_csv")
        ]
        
        for i, (label, report_type) in enumerate(report_types):
            btn = tk.Button(report_btn_frame, text=label, 
                           command=lambda rt=report_type: self.generate_report(rt),
                           bg=COLORS['primary'], fg="white",
                           font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="ew")
        
        # Report display
        report_display_frame = tk.LabelFrame(reports_frame, text="Report Output", 
                                             bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_LARGE, "bold"))
        report_display_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.report_text = scrolledtext.ScrolledText(report_display_frame, 
                                                     font=(FONT_FAMILY, FONT_SIZE_NORMAL),
                                                     wrap=tk.WORD)
        self.report_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def setup_dashboard_tab(self):
        dashboard_frame = tk.Frame(self.notebook, bg=COLORS['white'])
        self.notebook.add(dashboard_frame, text="📊 Dashboard")
        self.dashboard_frame = dashboard_frame
        # Add summary labels and chart area
        self.summary_label = tk.Label(dashboard_frame, text="", bg=COLORS['white'], font=(FONT_FAMILY, FONT_SIZE_NORMAL, "bold"))
        self.summary_label.pack(pady=5)
        self.chart_canvas = None
        self.show_dashboard()

    def show_dashboard(self):
        if self.df is not None and 'category' in self.df.columns and 'quantity' in self.df.columns:
            summary = self.df.groupby('category')['quantity'].sum()
            fig, ax = plt.subplots(figsize=(5,3))
            summary.plot(kind='bar', ax=ax)
            ax.set_title('Stock by Category')
            if hasattr(self, 'chart_canvas') and self.chart_canvas:
                self.chart_canvas.get_tk_widget().destroy()
            self.chart_canvas = FigureCanvasTkAgg(fig, master=self.dashboard_frame)
            self.chart_canvas.draw()
            self.chart_canvas.get_tk_widget().pack()
            self.summary_label.config(text=f"Total Items: {len(self.df)} | Categories: {self.df['category'].nunique()}")
        else:
            self.summary_label.config(text="No tabular data for dashboard. Upload a CSV/XLSX file.")
            if hasattr(self, 'chart_canvas') and self.chart_canvas:
                self.chart_canvas.get_tk_widget().destroy()
                self.chart_canvas = None

    def setup_status_bar(self):
        """Setup the status bar"""
        self.status_bar = tk.Label(self.root, text="Ready", bd=1, relief=tk.SUNKEN, 
                                   anchor=tk.W, bg=COLORS['status'], 
                                   font=(FONT_FAMILY, FONT_SIZE_SMALL, "italic"))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def setup_logging(self):
        """Setup logging configuration"""
        logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    
    def test_llm_connection(self):
        """Test connection to LLM"""
        try:
            if self.llm_client.test_connection():
                self.update_status("LLM connection successful")
                logger.info("LLM connection test passed")
            else:
                self.update_status("LLM connection failed")
                logger.warning("LLM connection test failed")
        except Exception as e:
            self.update_status("LLM connection error")
            logger.error(f"LLM connection test error: {str(e)}")
    
    def update_status(self, message: str):
        """Update status bar message"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()
        logger.info(f"Status: {message}")
    
    def load_files(self):
        file_paths = filedialog.askopenfilenames(filetypes=[
            ("All Supported", "*.csv *.xlsx *.xls *.pdf *.docx *.txt"),
            ("CSV Files", "*.csv"),
            ("Excel Files", "*.xlsx *.xls"),
            ("PDF Files", "*.pdf"),
            ("Word Files", "*.docx"),
            ("Text Files", "*.txt"),
            ("All Files", "*.*"),
        ])
        dfs, texts, file_names = [], [], []
        for file_path in file_paths:
            ext = os.path.splitext(file_path)[1].lower()
            file_names.append(os.path.basename(file_path))
            if ext in [".csv", ".xlsx", ".xls"]:
                df = pd.read_csv(file_path) if ext == ".csv" else pd.read_excel(file_path)
                dfs.append(df)
            elif ext == ".pdf":
                with open(file_path, "rb") as f:
                    text = "".join([page.extract_text() for page in PdfReader(f).pages])
                texts.append(text)
            elif ext == ".docx":
                doc = Document(file_path)
                text = "\n".join([p.text for p in doc.paragraphs])
                texts.append(text)
            elif ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    texts.append(f.read())
        self.df = pd.concat(dfs, ignore_index=True) if dfs else None
        self.file_content = "\n\n".join(texts) if texts else None
        self.session = {
            "file_paths": file_paths,
            "file_names": file_names,
            "df": self.df,
            "file_content": self.file_content,
            "questions": [],
            "answers": [],
            "urls": [],
            "url_contents": [],
        }
        self.update_ui_after_upload()
        self.update_uploaded_files_list()

    def update_uploaded_files_list(self):
        if hasattr(self, 'uploaded_files_listbox'):
            self.uploaded_files_listbox.delete(0, tk.END)
            for fname in self.session.get("file_names", []):
                self.uploaded_files_listbox.insert(tk.END, fname)

    def load_document_file(self):
        """Load document file (PDF/DOCX/TXT)"""
        self.update_status("Opening document selection dialog...")
        
        file_path = filedialog.askopenfilename(
            title="Select Document File",
            filetypes=[
                ("PDF files", "*.pdf"),
                ("Word files", "*.docx"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.update_status(f"Processing document: {os.path.basename(file_path)}")
            
            # Process document
            result = self.document_processor.process_document_with_urls(file_path)
            
            if result['success']:
                self.document_content = result['text']
                self.document_urls = result['urls']
                
                # Update UI
                self.doc_info_label.config(text=f"Document: {os.path.basename(file_path)}")
                self.doc_content_text.delete(1.0, tk.END)
                self.doc_content_text.insert(1.0, self.document_content[:2000] + "..." if len(self.document_content) > 2000 else self.document_content)
                
                # Update URL list
                self.url_listbox.delete(0, tk.END)
                for url in self.document_urls:
                    self.url_listbox.insert(tk.END, url)
                
                self.update_status(f"Document processed: {len(self.document_content)} chars, {len(self.document_urls)} URLs")
            else:
                messagebox.showerror("Document Error", f"Failed to process document: {result['error']}")
                self.update_status("Document processing failed")
    
    def _load_file_to_dataframe(self, file_path: str) -> Optional[pd.DataFrame]:
        """Load file into DataFrame with error handling"""
        if not os.path.exists(file_path):
            messagebox.showerror("File Error", "Selected file does not exist")
            return None
        
        try:
            if file_path.lower().endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path, engine='openpyxl')
            elif file_path.lower().endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                messagebox.showerror("File Format Error", "Unsupported file format")
                return None
            
            return df
            
        except Exception as e:
            messagebox.showerror("File Loading Error", f"Error loading file: {str(e)}")
            return None
    
    def update_ui_after_upload(self):
        # Clear previous Q&A and preview
        self.answer_output.delete(1.0, tk.END)
        self.question_entry.delete(0, tk.END)
        if hasattr(self, 'questions_frame'):
            for widget in self.questions_frame.winfo_children():
                widget.destroy()
        # Update data preview and questions
        self.update_data_preview()
        self.generate_questions()
        self.extract_and_fetch_urls()
        self.ask_btn.config(state=tk.NORMAL)
        self.update_status("File loaded and ready for questions.")
        # Show tooltips for question buttons
        if hasattr(self, 'questions_frame'):
            for btn in self.questions_frame.winfo_children():
                self.add_tooltip(btn, "Click to ask this question about the uploaded file")

    def ask_question(self, question):
        # Only trigger LLM if a valid question is provided
        if not question or not question.strip():
            messagebox.showwarning("Empty Question", "Please enter a question")
            return
        self.question_entry.delete(0, tk.END)
        self.question_entry.insert(0, question)
        self.ask_question_async()

    def ask_question_async(self):
        # Only allow if a valid question is present
        question = self.question_entry.get().strip()
        if not question:
            messagebox.showwarning("Empty Question", "Please enter a question")
            return
        if self.df is None and not getattr(self, 'file_content', None):
            messagebox.showwarning("No Data", "Please load inventory data or a document first")
            return
        self.ask_btn.config(state=tk.DISABLED)
        self.progress_bar.start()
        self.answer_output.delete(1.0, tk.END)
        self.update_status("Processing question...")
        self.llm_client.query_async(
            self._build_prompt(question),
            self._on_llm_response
        )

    def _build_prompt(self, question: str) -> str:
        """Build the LLM prompt with inventory and document data"""
        # Filter data for context
        filtered_df = self.data_processor.filter_data_for_context(self.df, question)
        inventory_text = filtered_df.to_string(index=False)
        
        # Build context
        context_parts = [
            f"You are an intelligent assistant for 'SASTHA MOBILE', a mobile accessories shop.",
            f"Your primary goal is to answer questions accurately and concisely based on the provided data.",
            f"Do not invent information or use external knowledge. If the answer cannot be found in the data, state that."
        ]
        
        # Add inventory data
        context_parts.append(f"\nINVENTORY DATA:\n```csv\n{inventory_text}\n```")
        
        # Add document content if available
        if self.document_content:
            context_parts.append(f"\nDOCUMENT CONTENT:\n{self.document_content[:2000]}...")
        
        # Add question
        context_parts.append(f"\nQuestion: {question}\n\nAnswer:")
        
        return "\n".join(context_parts)
    
    def _on_llm_response(self, success: bool, response: str):
        """Handle LLM response"""
        # Re-enable UI
        self.ask_btn.config(state=tk.NORMAL)
        self.progress_bar.stop()
        
        if success:
            self.answer_output.delete(1.0, tk.END)
            self.answer_output.insert(1.0, response)
            self.update_status("Question answered successfully")
            # Track Q&A in session
            q = self.question_entry.get().strip()
            if q:
                self.session.setdefault("questions", []).append(q)
                self.session.setdefault("answers", []).append(response)
        else:
            self.answer_output.delete(1.0, tk.END)
            self.answer_output.insert(1.0, f"Error: {response}")
            self.update_status("Question failed")
    
    def fetch_url_content(self):
        """Fetch content from URLs found in documents"""
        if not self.document_urls:
            messagebox.showinfo("No URLs", "No URLs found in loaded documents")
            return
        
        self.update_status("Fetching URL content...")
        
        # Fetch URLs asynchronously
        def fetch_complete(success: bool, result: str):
            if success:
                self.answer_output.delete(1.0, tk.END)
                self.answer_output.insert(1.0, result)
                self.update_status("URL content fetched successfully")
            else:
                messagebox.showerror("URL Error", f"Failed to fetch URLs: {result}")
                self.update_status("URL fetching failed")
        
        # Start async URL fetching
        threading.Thread(
            target=lambda: fetch_complete(True, self.url_fetcher.fetch_and_summarize_urls(self.document_urls)),
            daemon=True
        ).start()
    
    def generate_report(self, report_type: str):
        """Generate various reports"""
        if self.df is None:
            messagebox.showwarning("No Data", "Please load inventory data first")
            return
        
        self.update_status(f"Generating {report_type} report...")
        
        if report_type == "export_csv":
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")]
            )
            if file_path:
                success = self.data_processor.export_to_csv(self.df, file_path)
                if success:
                    self.update_status("Data exported successfully")
                else:
                    self.update_status("Export failed")
        else:
            # Generate summary
            summary = self.data_processor.generate_inventory_summary(self.df)
            
            # Generate report
            report = self.llm_client.generate_inventory_report(summary, report_type)
            
            # Display report
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, report)
            self.update_status(f"{report_type} report generated")
    
    def copy_to_clipboard(self):
        """Copy answer to clipboard"""
        try:
            answer_text = self.answer_output.get(1.0, tk.END).strip()
            if answer_text:
                self.root.clipboard_clear()
                self.root.clipboard_append(answer_text)
                self.update_status("Answer copied to clipboard")
            else:
                messagebox.showinfo("No Content", "No answer to copy")
        except Exception as e:
            messagebox.showerror("Copy Error", f"Failed to copy: {str(e)}")

    def clear_file(self):
        self.df = None
        self.document_content = ""
        self.document_urls = []
        self.file_type = None
        self.session = {}
        self.update_data_preview()
        self.answer_output.delete(1.0, tk.END)
        if hasattr(self, 'doc_content_text'):
            self.doc_content_text.delete(1.0, tk.END)
        if hasattr(self, 'url_listbox'):
            self.url_listbox.delete(0, tk.END)
        if hasattr(self, 'questions_frame'):
            for widget in self.questions_frame.winfo_children():
                widget.destroy()
        self.ask_btn.config(state=tk.DISABLED)
        self.update_status("Session cleared. Ready for new upload.")

    def generate_questions(self):
        questions = []
        if hasattr(self, 'file_type') and self.file_type == "table" and self.df is not None:
            cols = list(self.df.columns)
            for col in cols:
                if pd.api.types.is_numeric_dtype(self.df[col]):
                    questions.append(f"What is the average value of '{col}'?")
                    questions.append(f"Show me the top 5 items by '{col}'.")
                else:
                    questions.append(f"List all unique values in '{col}'.")
            questions.append("Show me the total inventory value.")
        elif hasattr(self, 'file_type') and self.file_content:
            # Use simple heuristics for document questions
            title = re.search(r"(title|paper title)[:\-]?\s*(.*)", self.file_content, re.IGNORECASE)
            authors = re.search(r"(author|authors)[:\-]?\s*(.*)", self.file_content, re.IGNORECASE)
            year = re.search(r"(year|publication year)[:\-]?\s*(\d{4})", self.file_content, re.IGNORECASE)
            if title: questions.append(f"What is the title of this document?")
            if authors: questions.append(f"Who are the authors?")
            if year: questions.append(f"What is the publication year?")
            questions.append("Summarize this document.")
        self.session["questions"] = questions
        self.display_questions()

    def display_questions(self):
        if not hasattr(self, 'questions_frame'):
            return
        for widget in self.questions_frame.winfo_children():
            widget.destroy()
        for q in self.session.get("questions", []):
            btn = tk.Button(self.questions_frame, text=q, command=lambda q=q: self.ask_question(q))
            btn.pack(side=tk.LEFT, padx=2, pady=2)

    def extract_and_fetch_urls(self):
        text = self.document_content if self.document_content else ""
        urls = []
        if self.df is not None and "link" in self.df.columns:
            urls = self.df["link"].dropna().tolist()
        else:
            urls = re.findall(r"https?://[^\s]+", text)
        self.document_urls = urls
        url_contents = []
        for url in urls:
            try:
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.content, "html.parser")
                    title = soup.title.string if soup.title else url
                    url_contents.append({"url": url, "title": title, "content": soup.get_text()[:500]})
            except Exception as e:
                url_contents.append({"url": url, "title": "Error", "content": str(e)})
        self.session["url_contents"] = url_contents

    def build_prompt(self, question):
        context = ""
        if hasattr(self, 'file_type') and self.file_type == "table" and self.df is not None:
            context += f"Table data:\n{self.df.head(20).to_string(index=False)}\n"
        if hasattr(self, 'file_type') and self.file_type == "text" and self.document_content:
            context += f"Document content:\n{self.document_content[:2000]}\n"
        if self.session.get("url_contents"):
            for url_info in self.session["url_contents"]:
                context += f"URL: {url_info['url']}\nTitle: {url_info['title']}\nContent: {url_info['content']}\n"
        prompt = f"{context}\nQuestion: {question}\nAnswer:"
        return prompt

    def export_qa_session(self):
        if not self.session.get("questions") or not self.session.get("answers"):
            messagebox.showinfo("No Q&A", "No Q&A session to export.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".txt")
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                for q, a in zip(self.session["questions"], self.session["answers"]):
                    f.write(f"Q: {q}\nA: {a}\n\n")
            messagebox.showinfo("Exported", f"Q&A session exported to {file_path}")

    def export_qa_session_pdf(self):
        if not self.session.get("questions") or not self.session.get("answers"):
            messagebox.showinfo("No Q&A", "No Q&A session to export.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".pdf")
        if file_path:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            for q, a in zip(self.session["questions"], self.session["answers"]):
                pdf.multi_cell(0, 10, f"Q: {q}\nA: {a}\n", align='L')
            pdf.output(file_path)
            messagebox.showinfo("Exported", f"Q&A session exported to {file_path}")

    # Add tooltips for buttons
    def add_tooltip(self, widget, text):
        def on_enter(event):
            self.status_bar.config(text=text)
        def on_leave(event):
            self.status_bar.config(text="Ready")
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    # In setup_inventory_tab, after creating buttons:
    # self.add_tooltip(self.load_inventory_btn, "Upload inventory or document file (CSV, XLSX, PDF, DOCX, TXT)")
    # self.add_tooltip(self.ask_btn, "Ask a question about the uploaded file")
    # self.add_tooltip(clear_btn, "Clear the uploaded file and reset session")

    def update_data_preview(self):
        # Clear the treeview if it exists
        if hasattr(self, 'tree'):
            for item in self.tree.get_children():
                self.tree.delete(item)
        # Show DataFrame if present
        if getattr(self, 'df', None) is not None:
            self.tree['columns'] = list(self.df.columns)
            self.tree['show'] = 'headings'
            for col in self.df.columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, width=100, minwidth=50)
            for i, row in self.df.head(100).iterrows():
                values = [str(val) if pd.notna(val) else "" for val in row]
                self.tree.insert("", tk.END, values=values)
            if hasattr(self, 'answer_output'):
                self.answer_output.delete(1.0, tk.END)
        # Show text preview if only file_content is present
        elif getattr(self, 'file_content', None):
            if hasattr(self, 'answer_output'):
                self.answer_output.delete(1.0, tk.END)
                self.answer_output.insert(1.0, self.file_content[:2000] + ("..." if len(self.file_content) > 2000 else ""))
        else:
            if hasattr(self, 'answer_output'):
                self.answer_output.delete(1.0, tk.END)


def main():
    """Main application entry point"""
    root = tk.Tk()
    app = EnhancedInventoryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main() 