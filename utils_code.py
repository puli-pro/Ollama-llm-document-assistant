import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import pandas as pd
import requests
import os

class InventoryApp:
    """
    A Tkinter application for managing mobile accessory inventory.
    Allows users to load Excel/CSV files and ask questions about the inventory
    using a local Large Language Model (LLM) via Ollama.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("SASTHA MOBILE Inventory Assistant")
        self.df = None # Stores the loaded pandas DataFrame
        self.llm_api_url = "http://localhost:11434/api/generate" # Default Ollama API endpoint
        self.llm_model = "llama3" # Default LLM model to use with Ollama

        # --- UI Configuration and Styling ---
        self.root.geometry("900x700") # Set initial window size
        self.root.resizable(True, True) # Allow window resizing
        self.root.configure(bg="#f0f0f0") # Light grey background for the main window

        # Main frame for better organization and padding
        main_frame = tk.Frame(root, bg="#f0f0f0", padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Configure column to expand with window resizing
        main_frame.columnconfigure(0, weight=1)

        # --- Inventory File Section ---
        file_frame = tk.LabelFrame(main_frame, text="1. Load Inventory File", bg="#ffffff",
                                   padx=15, pady=15, borderwidth=2, relief="groove",
                                   font=("Arial", 11, "bold"))
        file_frame.grid(row=0, column=0, sticky="ew", pady=10)
        file_frame.columnconfigure(0, weight=1) # Allow content in this frame to expand

        self.upload_btn = tk.Button(file_frame, text="📁 Load Inventory Excel/CSV", command=self.load_excel,
                                    bg="#4CAF50", fg="white", font=("Arial", 10, "bold"),
                                    relief="raised", bd=3, activebackground="#45a049")
        self.upload_btn.grid(row=0, column=0, pady=5, padx=5, sticky="ew")

        tk.Label(file_frame, text="Inventory Preview (first 10 rows):", bg="#ffffff",
                 font=("Arial", 9, "bold")).grid(row=1, column=0, sticky="w", pady=(10, 2))
        self.preview = scrolledtext.ScrolledText(file_frame, height=8, width=80,
                                                 font=("Consolas", 9), relief="sunken", bd=2,
                                                 wrap=tk.WORD) # Wrap long lines
        self.preview.grid(row=2, column=0, pady=5, padx=5, sticky="nsew")
        file_frame.rowconfigure(2, weight=1) # Allow preview text area to expand vertically

        # --- Ask Question Section ---
        question_frame = tk.LabelFrame(main_frame, text="2. Ask Your Inventory Question", bg="#ffffff",
                                       padx=15, pady=15, borderwidth=2, relief="groove",
                                       font=("Arial", 11, "bold"))
        question_frame.grid(row=1, column=0, sticky="ew", pady=10)
        question_frame.columnconfigure(0, weight=1)

        self.question_label = tk.Label(question_frame, text="Enter your question about the loaded inventory:",
                                       bg="#ffffff", font=("Arial", 10, "bold"))
        self.question_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.question_entry = tk.Entry(question_frame, width=80, font=("Arial", 10),
                                       relief="sunken", bd=2)
        self.question_entry.grid(row=1, column=0, pady=5, padx=5, sticky="ew")

        self.ask_btn = tk.Button(question_frame, text="🤖 Ask LLM", command=self.ask_question,
                                 state=tk.DISABLED, # Initially disabled until file is loaded
                                 bg="#008CBA", fg="white", font=("Arial", 10, "bold"),
                                 relief="raised", bd=3, activebackground="#007bb5")
        self.ask_btn.grid(row=2, column=0, pady=10, padx=5, sticky="ew")

        # --- LLM Answer Section ---
        answer_frame = tk.LabelFrame(main_frame, text="3. LLM Answer", bg="#ffffff",
                                      padx=15, pady=15, borderwidth=2, relief="groove",
                                      font=("Arial", 11, "bold"))
        answer_frame.grid(row=2, column=0, sticky="nsew", pady=10)
        answer_frame.columnconfigure(0, weight=1)
        answer_frame.rowconfigure(0, weight=1) # Allow answer text area to expand vertically

        self.answer_output = scrolledtext.ScrolledText(answer_frame, height=10, width=200,
                                                       font=("Arial", 10), relief="sunken", bd=2,
                                                       wrap=tk.WORD) # Wrap long lines
        self.answer_output.grid(row=0, column=0, pady=5, padx=5, sticky="nsew")

        # --- Status Bar ---
        self.status_bar = tk.Label(root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W,
                                   bg="#e0e0e0", font=("Arial", 9, "italic"), fg="#333333")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status(self, message):
        """
        Updates the message displayed in the status bar at the bottom of the window.
        Forces a UI update to ensure the message is immediately visible.
        """
        self.status_bar.config(text=message)
        self.root.update_idletasks() # Force UI update

    def load_excel(self):
        """
        Opens a file dialog for the user to select an Excel or CSV file.
        Loads the selected file into a pandas DataFrame and displays a preview
        of the first few rows in the UI. Handles various file loading errors.
        """
        self.update_status("Opening file selection dialog...")
        # Use .lower() for file extensions to ensure case-insensitivity
        file_path = filedialog.askopenfilename(
            title="Select Inventory File (Excel or CSV)",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        print(f"Debug: Selected file path: '{file_path}'") # Debugging print to console

        if file_path: # Check if a file was actually selected (not cancelled)
            self.update_status(f"Attempting to load: {os.path.basename(file_path)}...")
            self.df = self._load_file_to_dataframe(file_path)
            if self.df is not None:
                self.preview.delete("1.0", tk.END) # Clear existing preview
                # Display only the first 10 rows to avoid overwhelming the preview for very large files
                self.preview.insert(tk.END, self.df.head(10).to_string(index=False))
                if len(self.df) > 10:
                    self.preview.insert(tk.END, "\n\n... (displaying first 10 rows, full data loaded)")
                self.ask_btn.config(state=tk.NORMAL) # Enable the "Ask LLM" button
                self.update_status(f"File '{os.path.basename(file_path)}' loaded. Rows: {len(self.df)}, Columns: {len(self.df.columns)}")
                self.answer_output.delete("1.0", tk.END) # Clear any previous LLM answer
            else:
                self.ask_btn.config(state=tk.DISABLED) # Keep button disabled if file loading failed
                self.update_status("File loading failed. Please check error message.")
        else:
            self.update_status("File selection cancelled by user.")

    def _load_file_to_dataframe(self, file_path):
        """
        Internal helper function to handle the actual pandas DataFrame loading.
        Includes error handling for file existence, format, and missing dependencies.
        """
        if not os.path.exists(file_path):
            messagebox.showerror("File Error", "Error: The selected file does not exist at the specified path.")
            return None

        try:
            # Check file extension (case-insensitive) to determine loading method
            if file_path.lower().endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path, engine='openpyxl')
            elif file_path.lower().endswith('.csv'):
                df = pd.read_csv(file_path)
            else:
                messagebox.showerror("File Format Error",
                                     "Unsupported file format. Please select an Excel (.xlsx, .xls) or CSV (.csv) file.")
                return None
            print(f"Debug: DataFrame loaded successfully. Head:\n{df.head()}") # Debugging print
            return df
        except ImportError:
            # Specific error for missing openpyxl, which is common for Excel files
            messagebox.showerror("Dependency Error",
                                 "Missing required library: 'openpyxl' for Excel files. "
                                 "Please install it using: 'pip install openpyxl'")
            return None
        except pd.errors.EmptyDataError:
            messagebox.showerror("File Content Error", "The selected CSV file is empty or contains no data.")
            return None
        except Exception as e:
            # Catch any other general exceptions during file reading
            messagebox.showerror("File Loading Error", f"An unexpected error occurred while loading the file:\n{e}\n"
                                                      "Please ensure the file is not corrupted and is in a valid format.")
            return None

    def ask_question(self):
        """
        Retrieves the user's question and the loaded inventory data,
        constructs a prompt for the LLM, sends it to the Ollama API,
        and displays the LLM's answer. Handles various LLM interaction errors.
        """
        if self.df is None:
            messagebox.showwarning("No Inventory Loaded", "Please load an inventory Excel or CSV file first before asking a question.")
            return

        question = self.question_entry.get().strip() # Get question and remove leading/trailing whitespace
        if not question:
            messagebox.showwarning("Empty Question", "Please enter a question to ask about your inventory.")
            return

        # Clear previous answer and update status to indicate loading
        self.answer_output.delete("1.0", tk.END)
        self.update_status("Querying LLM... This may take a moment.")
        self.ask_btn.config(state=tk.DISABLED) # Disable the button to prevent multiple queries

        # Convert the entire DataFrame to a string.
        # IMPORTANT: For very large datasets, this string might exceed the LLM's context window.
        # For production, consider advanced techniques like RAG (Retrieval Augmented Generation)
        # or summarizing data before sending to the LLM.
        inventory_text = self.df.to_string(index=False)

        # --- Construct the LLM Prompt ---
        # This prompt guides the LLM on its role, provides the context (inventory),
        # and clearly states the user's question.
        prompt = (
            f"You are an intelligent assistant for 'SASTHA MOBILE', a mobile accessories shop.\n"
            f"Your primary goal is to answer questions accurately and concisely based solely on the provided inventory data.\n"
            f"Do not invent information or use external knowledge. If the answer cannot be found in the inventory, state that.\n"
            f"Here is the current inventory data. It is formatted as a table:\n\n"
            f"```csv\n{inventory_text}\n```\n\n" # Using ```csv``` markdown block to help LLM parse tabular data
            f"Based on the inventory data provided above, please answer the following question clearly and concisely:\n\n"
            f"Question: {question}\n\n"
            f"Answer:" # The LLM will complete this "Answer:" prefix
        )
        print(f"Debug: Sending prompt to LLM (first 500 chars):\n{prompt[:500]}...") # Debugging print

        try:
            # Make a POST request to the Ollama API endpoint
            response = requests.post(
                self.llm_api_url,
                json={"model": self.llm_model, "prompt": prompt, "stream": False},
                timeout=180 # Set a generous timeout (e.g., 180 seconds) for LLM response
            )
            response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx status codes)

            # Parse the JSON response from Ollama
            llm_response_data = response.json()
            # Extract the 'response' field, providing a fallback if not found
            answer = llm_response_data.get("response", "Error: LLM response structure unexpected or 'response' key missing.")

            self.answer_output.insert(tk.END, answer) # Display the LLM's answer
            self.update_status("LLM query completed successfully.")

        except requests.exceptions.ConnectionError:
            messagebox.showerror("Connection Error",
                                 "Could not connect to the Ollama server. Please ensure Ollama is running and accessible at "
                                 f"'{self.llm_api_url}'. You might need to start Ollama or check your network connection.")
            self.update_status("LLM connection failed.")
        except requests.exceptions.Timeout:
            messagebox.showerror("Timeout Error",
                                 "The request to the Ollama server timed out. The LLM might be taking too long to respond, "
                                 "or the model is too large for your system's resources.")
            self.update_status("LLM query timed out.")
        except requests.exceptions.RequestException as e:
            # Catches other request-related errors (e.g., HTTP errors, too many redirects)
            messagebox.showerror("LLM Request Error", f"An error occurred while querying the LLM API:\n{e}")
            self.update_status("LLM query failed.")
        except KeyError:
            # Catches errors if the 'response' key is not found in the LLM's JSON output
            messagebox.showerror("LLM Response Parsing Error", "Unexpected response format from LLM. The 'response' key was not found in the JSON output.")
            self.update_status("LLM response parsing failed.")
        except Exception as e:
            # Catch any other unexpected errors
            messagebox.showerror("An Unexpected Error", f"An unexpected error occurred during LLM interaction:\n{e}")
            self.update_status("An unexpected error occurred.")
        finally:
            self.ask_btn.config(state=tk.NORMAL) # Re-enable the "Ask LLM" button after query (or error)

# --- Application Entry Point ---
if __name__ == "__main__":
    # Create the main Tkinter window
    root = tk.Tk()
    # Instantiate and run the InventoryApp
    app = InventoryApp(root)
    root.mainloop() # Start the Tkinter event loop
