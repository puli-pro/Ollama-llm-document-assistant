"""
URL Fetcher Module
Handles fetching content from URLs found in inventory data or documents
"""

import requests
import logging
from typing import Optional, Dict, List
from urllib.parse import urlparse
import time
from bs4 import BeautifulSoup
import re

from config import REQUEST_TIMEOUT, MAX_URL_CONTENT_LENGTH

logger = logging.getLogger(__name__)


class URLFetcher:
    """
    Handles fetching and processing content from URLs
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SASTHA-MOBILE-Inventory-Assistant/2.0.0'
        })
    
    def fetch_url_content(self, url: str) -> Optional[Dict]:
        """
        Fetch content from a URL
        
        Args:
            url: URL to fetch content from
            
        Returns:
            Dictionary containing fetched content and metadata, or None if failed
        """
        if not self._is_valid_url(url):
            logger.warning(f"Invalid URL format: {url}")
            return None
        
        try:
            logger.info(f"Fetching content from: {url}")
            
            response = self.session.get(
                url, 
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Check content length
            content_length = len(response.content)
            if content_length > MAX_URL_CONTENT_LENGTH:
                logger.warning(f"Content too large ({content_length} bytes) for URL: {url}")
                return None
            
            content_type = response.headers.get('content-type', '').lower()
            
            if 'text/html' in content_type:
                return self._process_html_content(response.text, url)
            elif 'text/plain' in content_type:
                return self._process_text_content(response.text, url)
            elif 'application/pdf' in content_type:
                return self._process_pdf_content(response.content, url)
            else:
                logger.warning(f"Unsupported content type: {content_type} for URL: {url}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching URL {url}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching URL {url}: {str(e)}")
            return None
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def _process_html_content(self, html_content: str, url: str) -> Dict:
        """Process HTML content and extract relevant text"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Extract title
            title = soup.find('title')
            title_text = title.get_text() if title else "No title"
            
            # Extract meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = meta_desc.get('content') if meta_desc else ""
            
            return {
                'url': url,
                'title': title_text,
                'description': description,
                'content': text[:5000],  # Limit content length
                'content_type': 'html',
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Error processing HTML content from {url}: {str(e)}")
            return {
                'url': url,
                'content': html_content[:5000],
                'content_type': 'html',
                'success': False,
                'error': str(e)
            }
    
    def _process_text_content(self, text_content: str, url: str) -> Dict:
        """Process plain text content"""
        return {
            'url': url,
            'content': text_content[:5000],  # Limit content length
            'content_type': 'text',
            'success': True
        }
    
    def _process_pdf_content(self, pdf_content: bytes, url: str) -> Dict:
        """Process PDF content"""
        try:
            # Try to extract text from PDF
            import pypdf
            from io import BytesIO
            
            pdf_file = BytesIO(pdf_content)
            pdf_reader = pypdf.PdfReader(pdf_file)
            
            text_parts = []
            for page in pdf_reader.pages[:3]:  # Limit to first 3 pages
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from PDF page: {str(e)}")
                    continue
            
            text_content = "\n\n".join(text_parts)
            
            return {
                'url': url,
                'content': text_content[:5000],  # Limit content length
                'content_type': 'pdf',
                'success': True
            }
            
        except ImportError:
            logger.warning("pypdf not available for PDF processing")
            return {
                'url': url,
                'content': f"PDF content available but pypdf library not installed",
                'content_type': 'pdf',
                'success': False,
                'error': 'pypdf library not available'
            }
        except Exception as e:
            logger.error(f"Error processing PDF content from {url}: {str(e)}")
            return {
                'url': url,
                'content': f"Error processing PDF: {str(e)}",
                'content_type': 'pdf',
                'success': False,
                'error': str(e)
            }
    
    def fetch_multiple_urls(self, urls: List[str], delay: float = 1.0) -> Dict[str, Dict]:
        """
        Fetch content from multiple URLs with rate limiting
        
        Args:
            urls: List of URLs to fetch
            delay: Delay between requests in seconds
            
        Returns:
            Dictionary with URLs as keys and fetched content as values
        """
        results = {}
        
        for i, url in enumerate(urls):
            logger.info(f"Fetching URL {i+1}/{len(urls)}: {url}")
            
            result = self.fetch_url_content(url)
            if result:
                results[url] = result
            
            # Add delay between requests to be respectful
            if i < len(urls) - 1:  # Don't delay after the last request
                time.sleep(delay)
        
        return results
    
    def extract_urls_from_text(self, text: str) -> List[str]:
        """
        Extract URLs from text content
        
        Args:
            text: Text content to search for URLs
            
        Returns:
            List of found URLs
        """
        # URL regex pattern
        url_pattern = r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?'
        
        urls = re.findall(url_pattern, text, re.IGNORECASE)
        return list(set(urls))  # Remove duplicates
    
    def summarize_url_content(self, url_content: Dict) -> str:
        """
        Create a summary of URL content for LLM context
        
        Args:
            url_content: Dictionary containing URL content
            
        Returns:
            Formatted summary string
        """
        if not url_content.get('success', False):
            return f"Failed to fetch content from {url_content.get('url', 'unknown URL')}"
        
        url = url_content.get('url', '')
        title = url_content.get('title', 'No title')
        content = url_content.get('content', '')
        
        # Truncate content if too long
        if len(content) > 1000:
            content = content[:1000] + "..."
        
        summary = f"URL: {url}\n"
        if title and title != "No title":
            summary += f"Title: {title}\n"
        summary += f"Content: {content}\n"
        summary += "-" * 50 + "\n"
        
        return summary


# Utility function for batch processing
def fetch_and_summarize_urls(urls: List[str]) -> str:
    """
    Fetch content from multiple URLs and return a combined summary
    
    Args:
        urls: List of URLs to fetch
        
    Returns:
        Combined summary of all URL content
    """
    fetcher = URLFetcher()
    fetched_content = fetcher.fetch_multiple_urls(urls)
    
    if not fetched_content:
        return "No content could be fetched from the provided URLs."
    
    summaries = []
    for url, content in fetched_content.items():
        summary = fetcher.summarize_url_content(content)
        summaries.append(summary)
    
    return "\n\n".join(summaries) 