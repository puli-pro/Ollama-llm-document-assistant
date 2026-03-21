"""
LLM Client Module
Handles communication with the LLM API with async support and structured output
"""

import requests
import logging
import threading
import json
from typing import Optional, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor
import time

from config import (
    LLM_PROVIDER,
    LLM_API_URL,
    LLM_MODEL,
    OPENAI_API_KEY,
    OPENAI_API_URL,
    OPENAI_MODEL,
    LLM_TIMEOUT,
    LLM_MAX_TOKENS
)

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Client for communicating with Ollama or OpenAI APIs
    """

    def __init__(self, api_url: str = LLM_API_URL, model: str = LLM_MODEL):
        self.provider = LLM_PROVIDER
        self.api_url = api_url
        self.model = model
        self.timeout = LLM_TIMEOUT
        self.max_tokens = LLM_MAX_TOKENS
        self.executor = ThreadPoolExecutor(max_workers=2)

    def query(self, prompt: str, stream: bool = False) -> Optional[str]:
        """
        Send a query to the configured LLM provider.
        Default provider is Ollama to preserve existing architecture.
        """
        try:
            if self.provider == "openai":
                return self._query_openai(prompt, stream=stream)

            # Default provider path: Ollama
            try:
                return self._query_ollama(prompt, stream=stream)
            except Exception as ollama_error:
                # Optional fallback if Ollama model is unavailable and OpenAI is configured.
                if OPENAI_API_KEY and self._is_model_not_found_error(str(ollama_error)):
                    logger.warning(
                        "Ollama model not found. Falling back to OpenAI model '%s'.",
                        OPENAI_MODEL,
                    )
                    return self._query_openai(prompt, stream=stream)
                raise
        except Exception as e:
            logger.error(f"Error querying LLM ({self.provider}): {str(e)}")
            raise

    def _query_ollama(self, prompt: str, stream: bool = False) -> Optional[str]:
        logger.info(f"Sending query to Ollama (model: {self.model})")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": stream
        }

        response = requests.post(
            self.api_url,
            json=payload,
            timeout=self.timeout
        )

        if not response.ok:
            # Surface Ollama's error body so callers can diagnose missing models quickly.
            error_text = ""
            try:
                error_text = response.json().get("error", "")
            except Exception:
                error_text = response.text
            raise RuntimeError(
                f"Ollama request failed ({response.status_code}): {error_text or 'Unknown error'}"
            )

        response_data = response.json()
        llm_response = response_data.get("response", "")

        logger.info("Ollama query completed successfully")
        return llm_response

    def _query_openai(self, prompt: str, stream: bool = False) -> Optional[str]:
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set")

        logger.info(f"Sending query to OpenAI (model: {OPENAI_MODEL})")

        headers = {
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "max_tokens": min(self.max_tokens, 4096),
            "stream": False
        }

        response = requests.post(
            OPENAI_API_URL,
            headers=headers,
            json=payload,
            timeout=self.timeout
        )
        response.raise_for_status()
        data = response.json()

        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        logger.info("OpenAI query completed successfully")
        return content

    def _is_model_not_found_error(self, error_message: str) -> bool:
        """Detect Ollama model-not-found responses."""
        message = error_message.lower()
        return "model" in message and "not found" in message

    def query_async(self, prompt: str, callback: callable) -> threading.Thread:
        """
        Send a query to the LLM API asynchronously
        
        Args:
            prompt: The prompt to send to the LLM
            callback: Function to call with the result (success, response/error)
            
        Returns:
            Thread object for the async operation
        """
        def _async_query():
            try:
                result = self.query(prompt)
                callback(True, result)
            except Exception as e:
                callback(False, str(e))
        
        thread = threading.Thread(target=_async_query)
        thread.daemon = True
        thread.start()
        return thread
    
    def query_with_structured_output(self, prompt: str, output_format: str = "json") -> Optional[Dict]:
        """
        Query LLM with structured output format
        
        Args:
            prompt: The prompt to send to the LLM
            output_format: Desired output format ("json", "csv", "table")
            
        Returns:
            Structured response as dictionary or None if failed
        """
        # Add format instructions to the prompt
        format_instructions = self._get_format_instructions(output_format)
        enhanced_prompt = f"{prompt}\n\n{format_instructions}"
        
        try:
            response = self.query(enhanced_prompt)
            
            if output_format == "json":
                return self._parse_json_response(response)
            elif output_format == "csv":
                return self._parse_csv_response(response)
            elif output_format == "table":
                return self._parse_table_response(response)
            else:
                logger.warning(f"Unsupported output format: {output_format}")
                return {"text": response}
                
        except Exception as e:
            logger.error(f"Error in structured query: {str(e)}")
            return None
    
    def _get_format_instructions(self, output_format: str) -> str:
        """Get format instructions for the LLM"""
        if output_format == "json":
            return """
            Please provide your response in valid JSON format. 
            For inventory queries, structure the response as:
            {
                "summary": "Brief summary",
                "items": [
                    {
                        "name": "Product name",
                        "quantity": 10,
                        "price": 25.99,
                        "category": "Category name"
                    }
                ],
                "total_count": 5,
                "total_value": 129.95
            }
            """
        elif output_format == "csv":
            return """
            Please provide your response in CSV format with headers.
            Example:
            Product,Quantity,Price,Category
            iPhone Case,10,25.99,Accessories
            """
        elif output_format == "table":
            return """
            Please provide your response in a clear table format.
            Use | to separate columns and - for headers.
            Example:
            | Product | Quantity | Price | Category |
            |---------|----------|-------|----------|
            | iPhone Case | 10 | 25.99 | Accessories |
            """
        else:
            return ""
    
    def _parse_json_response(self, response: str) -> Optional[Dict]:
        """Parse JSON response from LLM"""
        try:
            # Try to find JSON in the response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start != -1 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            else:
                # If no JSON found, return as text
                return {"text": response}
                
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON response: {str(e)}")
            return {"text": response, "parse_error": str(e)}
    
    def _parse_csv_response(self, response: str) -> Optional[Dict]:
        """Parse CSV response from LLM"""
        try:
            lines = response.strip().split('\n')
            if len(lines) < 2:
                return {"text": response}
            
            headers = lines[0].split(',')
            data = []
            
            for line in lines[1:]:
                if line.strip():
                    values = line.split(',')
                    row = {}
                    for i, header in enumerate(headers):
                        if i < len(values):
                            row[header.strip()] = values[i].strip()
                        else:
                            row[header.strip()] = ""
                    data.append(row)
            
            return {"headers": headers, "data": data}
            
        except Exception as e:
            logger.warning(f"Failed to parse CSV response: {str(e)}")
            return {"text": response, "parse_error": str(e)}
    
    def _parse_table_response(self, response: str) -> Optional[Dict]:
        """Parse table response from LLM"""
        try:
            lines = response.strip().split('\n')
            if len(lines) < 3:
                return {"text": response}
            
            # Find header line (usually contains |)
            header_line = None
            for line in lines:
                if '|' in line and not line.strip().startswith('-'):
                    header_line = line
                    break
            
            if not header_line:
                return {"text": response}
            
            # Parse headers
            headers = [h.strip() for h in header_line.split('|')[1:-1]]
            data = []
            
            # Parse data rows
            for line in lines:
                if '|' in line and not line.strip().startswith('-') and line != header_line:
                    values = [v.strip() for v in line.split('|')[1:-1]]
                    row = {}
                    for i, header in enumerate(headers):
                        if i < len(values):
                            row[header] = values[i]
                        else:
                            row[header] = ""
                    data.append(row)
            
            return {"headers": headers, "data": data}
            
        except Exception as e:
            logger.warning(f"Failed to parse table response: {str(e)}")
            return {"text": response, "parse_error": str(e)}
    
    def generate_inventory_report(self, df_summary: Dict, query_type: str) -> str:
        """
        Generate a structured inventory report
        
        Args:
            df_summary: Summary of inventory data
            query_type: Type of report to generate
            
        Returns:
            Formatted report string
        """
        if query_type == "low_stock":
            return self._generate_low_stock_report(df_summary)
        elif query_type == "total_value":
            return self._generate_total_value_report(df_summary)
        elif query_type == "category_summary":
            return self._generate_category_summary_report(df_summary)
        else:
            return "Report type not supported"
    
    def _generate_low_stock_report(self, df_summary: Dict) -> str:
        """Generate low stock report"""
        report = f"""
        LOW STOCK REPORT
        ================
        Total Items: {df_summary.get('total_items', 0)}
        Low Stock Items (< 10 units): {df_summary.get('low_stock_items', 0)}
        Out of Stock Items: {df_summary.get('out_of_stock_items', 0)}
        
        Action Required: Please restock items with low inventory.
        """
        return report
    
    def _generate_total_value_report(self, df_summary: Dict) -> str:
        """Generate total value report"""
        total_value = df_summary.get('total_value', 0)
        report = f"""
        INVENTORY VALUE REPORT
        =====================
        Total Inventory Value: ${total_value:,.2f}
        Total Items: {df_summary.get('total_items', 0)}
        Categories: {df_summary.get('total_categories', 0)}
        Brands: {df_summary.get('total_brands', 0)}
        """
        return report
    
    def _generate_category_summary_report(self, df_summary: Dict) -> str:
        """Generate category summary report"""
        report = f"""
        CATEGORY SUMMARY REPORT
        ======================
        Total Categories: {df_summary.get('total_categories', 0)}
        Total Items: {df_summary.get('total_items', 0)}
        Total Brands: {df_summary.get('total_brands', 0)}
        """
        return report
    
    def test_connection(self) -> bool:
        """
        Test connection to the LLM API
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            test_prompt = "Hello, please respond with 'OK' if you can see this message."
            response = self.query(test_prompt)
            return response is not None and len(response.strip()) > 0
        except Exception as e:
            logger.error(f"LLM connection test failed: {str(e)}")
            return False