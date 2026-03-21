"""
Data Processor Module
Handles data cleaning, preprocessing, and context management for inventory data
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Optional, Tuple
import re
from datetime import datetime, timedelta

from config import DATA_CLEANING_ENABLED, MAX_CONTEXT_ROWS
from llm_client import LLMClient

logger = logging.getLogger(__name__)


class DataProcessor:
    """
    Handles data cleaning, preprocessing, and context management
    """
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client
        self.cleaning_history = []
    
    def clean_inventory_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess inventory data
        
        Args:
            df: Raw inventory DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        if not DATA_CLEANING_ENABLED:
            logger.info("Data cleaning disabled, returning original DataFrame")
            return df
        
        logger.info("Starting data cleaning process")
        original_shape = df.shape
        cleaned_df = df.copy()
        
        # 1. Remove completely empty rows and columns
        cleaned_df = self._remove_empty_rows_columns(cleaned_df)
        
        # 2. Clean column names
        cleaned_df = self._clean_column_names(cleaned_df)
        
        # 3. Standardize data types
        cleaned_df = self._standardize_data_types(cleaned_df)
        
        # 4. Clean text fields
        cleaned_df = self._clean_text_fields(cleaned_df)
        
        # 5. Handle missing values
        cleaned_df = self._handle_missing_values(cleaned_df)
        
        # 6. Standardize product names
        cleaned_df = self._standardize_product_names(cleaned_df)
        
        # 7. Validate and fix numeric fields
        cleaned_df = self._validate_numeric_fields(cleaned_df)
        
        final_shape = cleaned_df.shape
        logger.info(f"Data cleaning completed. Shape changed from {original_shape} to {final_shape}")
        
        return cleaned_df
    
    def _remove_empty_rows_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove completely empty rows and columns"""
        # Remove rows where all values are NaN
        df = df.dropna(how='all')
        
        # Remove columns where all values are NaN
        df = df.dropna(axis=1, how='all')
        
        return df
    
    def _clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize column names"""
        cleaned_columns = []
        
        for col in df.columns:
            # Convert to string and clean
            col_str = str(col).strip()
            
            # Remove special characters and replace spaces with underscores
            col_str = re.sub(r'[^\w\s]', '', col_str)
            col_str = re.sub(r'\s+', '_', col_str)
            
            # Convert to lowercase
            col_str = col_str.lower()
            
            # Handle common column name variations
            col_str = self._standardize_column_name(col_str)
            
            cleaned_columns.append(col_str)
        
        df.columns = cleaned_columns
        return df
    
    def _standardize_column_name(self, col_name: str) -> str:
        """Standardize common column name variations"""
        column_mappings = {
            'product_name': ['product', 'item', 'name', 'product_name', 'item_name'],
            'quantity': ['qty', 'quantity', 'stock', 'inventory', 'units'],
            'price': ['cost', 'price', 'unit_price', 'selling_price'],
            'category': ['cat', 'category', 'type', 'product_type'],
            'brand': ['manufacturer', 'brand', 'company'],
            'sku': ['sku', 'product_code', 'item_code', 'code'],
            'description': ['desc', 'description', 'details']
        }
        
        for standard_name, variations in column_mappings.items():
            if col_name in variations:
                return standard_name
        
        return col_name
    
    def _standardize_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize data types for common inventory fields"""
        for col in df.columns:
            col_lower = col.lower()
            
            # Convert quantity columns to numeric
            if any(qty_word in col_lower for qty_word in ['quantity', 'qty', 'stock', 'units']):
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Convert price columns to numeric
            elif any(price_word in col_lower for price_word in ['price', 'cost', 'amount']):
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Convert date columns
            elif any(date_word in col_lower for date_word in ['date', 'created', 'updated']):
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        return df
    
    def _clean_text_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean text fields by removing extra whitespace and standardizing"""
        for col in df.columns:
            if df[col].dtype == 'object':
                # Remove leading/trailing whitespace
                df[col] = df[col].astype(str).str.strip()
                
                # Replace multiple spaces with single space
                df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
                
                # Convert to title case for product names and categories
                if any(name_word in col.lower() for name_word in ['name', 'product', 'category', 'brand']):
                    df[col] = df[col].str.title()
        
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values intelligently"""
        for col in df.columns:
            if df[col].isnull().sum() > 0:
                col_lower = col.lower()
                
                # For numeric columns, fill with 0 or median
                if pd.api.types.is_numeric_dtype(df[col]):
                    if 'quantity' in col_lower or 'stock' in col_lower:
                        df[col] = df[col].fillna(0)
                    else:
                        df[col] = df[col].fillna(df[col].median())
                
                # For text columns, fill with 'Unknown' or most common value
                else:
                    if df[col].notna().sum() > 0:
                        most_common = df[col].mode().iloc[0] if not df[col].mode().empty else 'Unknown'
                        df[col] = df[col].fillna(most_common)
                    else:
                        df[col] = df[col].fillna('Unknown')
        
        return df
    
    def _standardize_product_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize product names using LLM if available"""
        if self.llm_client is None:
            return df
        
        # Find product name column
        product_col = None
        for col in df.columns:
            if any(name_word in col.lower() for name_word in ['product', 'name', 'item']):
                product_col = col
                break
        
        if product_col is None:
            return df
        
        # Get unique product names
        unique_products = df[product_col].unique()
        
        # Create standardization mapping
        standardization_map = {}
        
        for product in unique_products:
            if pd.isna(product) or product == 'Unknown':
                continue
            
            # Ask LLM to standardize product name
            prompt = f"""
            Standardize this product name for inventory management. 
            Remove unnecessary words, standardize common terms, and make it concise.
            
            Product name: {product}
            
            Return only the standardized name, nothing else.
            """
            
            try:
                response = self.llm_client.query(prompt)
                if response and response.strip():
                    standardized_name = response.strip()
                    if standardized_name != product:
                        standardization_map[product] = standardized_name
            except Exception as e:
                logger.warning(f"Failed to standardize product name '{product}': {str(e)}")
        
        # Apply standardization
        df[product_col] = df[product_col].replace(standardization_map)
        
        return df
    
    def _validate_numeric_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and fix numeric fields"""
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                # Remove negative values for quantities
                if any(qty_word in col.lower() for qty_word in ['quantity', 'qty', 'stock']):
                    df[col] = df[col].clip(lower=0)
                
                # Remove negative values for prices
                elif any(price_word in col.lower() for price_word in ['price', 'cost']):
                    df[col] = df[col].clip(lower=0)
        
        return df
    
    def filter_data_for_context(self, df: pd.DataFrame, query: str) -> pd.DataFrame:
        """
        Filter data based on query to manage context window
        
        Args:
            df: Full inventory DataFrame
            query: User query to determine relevant data
            
        Returns:
            Filtered DataFrame with relevant data
        """
        if len(df) <= MAX_CONTEXT_ROWS:
            return df
        
        # Simple keyword-based filtering
        query_lower = query.lower()
        relevant_columns = []
        
        # Determine relevant columns based on query
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in query_lower for keyword in ['stock', 'quantity', 'inventory']) and 'quantity' in col_lower:
                relevant_columns.append(col)
            elif any(keyword in query_lower for keyword in ['price', 'cost', 'value']) and 'price' in col_lower:
                relevant_columns.append(col)
            elif any(keyword in query_lower for keyword in ['category', 'type']) and 'category' in col_lower:
                relevant_columns.append(col)
            elif any(keyword in query_lower for keyword in ['brand', 'manufacturer']) and 'brand' in col_lower:
                relevant_columns.append(col)
        
        # If no specific columns identified, use all columns
        if not relevant_columns:
            relevant_columns = df.columns.tolist()
        
        # Filter based on relevance
        filtered_df = df[relevant_columns].copy()
        
        # If still too many rows, take a sample
        if len(filtered_df) > MAX_CONTEXT_ROWS:
            # Try to get most relevant rows first
            if 'quantity' in filtered_df.columns:
                # Sort by quantity to get items with stock
                filtered_df = filtered_df.sort_values('quantity', ascending=False)
            
            # Take the first MAX_CONTEXT_ROWS
            filtered_df = filtered_df.head(MAX_CONTEXT_ROWS)
        
        return filtered_df
    
    def generate_inventory_summary(self, df: pd.DataFrame) -> Dict:
        """
        Generate a summary of inventory data
        
        Args:
            df: Inventory DataFrame
            
        Returns:
            Dictionary containing summary statistics
        """
        summary = {
            'total_items': len(df),
            'total_categories': 0,
            'total_brands': 0,
            'total_value': 0,
            'low_stock_items': 0,
            'out_of_stock_items': 0
        }
        
        # Count categories
        category_col = None
        for col in df.columns:
            if 'category' in col.lower():
                category_col = col
                break
        
        if category_col:
            summary['total_categories'] = df[category_col].nunique()
        
        # Count brands
        brand_col = None
        for col in df.columns:
            if 'brand' in col.lower():
                brand_col = col
                break
        
        if brand_col:
            summary['total_brands'] = df[brand_col].nunique()
        
        # Calculate total value
        price_col = None
        quantity_col = None
        
        for col in df.columns:
            if 'price' in col.lower():
                price_col = col
            elif 'quantity' in col.lower():
                quantity_col = col
        
        if price_col and quantity_col:
            if pd.api.types.is_numeric_dtype(df[price_col]) and pd.api.types.is_numeric_dtype(df[quantity_col]):
                df['item_value'] = df[price_col] * df[quantity_col]
                summary['total_value'] = df['item_value'].sum()
        
        # Count low stock items
        if quantity_col and pd.api.types.is_numeric_dtype(df[quantity_col]):
            summary['low_stock_items'] = (df[quantity_col] < 10).sum()
            summary['out_of_stock_items'] = (df[quantity_col] == 0).sum()
        
        return summary
    
    def export_to_csv(self, df: pd.DataFrame, file_path: str) -> bool:
        """
        Export DataFrame to CSV file
        
        Args:
            df: DataFrame to export
            file_path: Output file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            df.to_csv(file_path, index=False)
            logger.info(f"Data exported successfully to {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to export data to {file_path}: {str(e)}")
            return False
    
    def get_data_preview(self, df: pd.DataFrame, max_rows: int = 10) -> str:
        """
        Get a formatted preview of the data
        
        Args:
            df: DataFrame to preview
            max_rows: Maximum number of rows to show
            
        Returns:
            Formatted preview string
        """
        preview_df = df.head(max_rows)
        
        # Format the preview
        preview_lines = []
        preview_lines.append(f"Data Preview ({len(df)} total rows, {len(df.columns)} columns):")
        preview_lines.append("=" * 50)
        preview_lines.append(preview_df.to_string(index=False))
        
        if len(df) > max_rows:
            preview_lines.append(f"\n... and {len(df) - max_rows} more rows")
        
        return "\n".join(preview_lines) 