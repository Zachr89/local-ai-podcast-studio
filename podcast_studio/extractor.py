"""Content extraction from various sources."""
import re
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader


class ContentExtractor:
    """Extract and clean content from URLs, PDFs, and text files."""
    
    def __init__(self, max_length: int = 50000):
        self.max_length = max_length
    
    def extract(self, source: str, is_url: bool = True) -> dict:
        """
        Extract content from a source.
        
        Args:
            source: URL string or file path
            is_url: Whether source is a URL (True) or local file (False)
        
        Returns:
            dict with keys: title, content, metadata
        """
        if is_url:
            return self._extract_from_url(source)
        else:
            return self._extract_from_file(source)
    
    def _extract_from_url(self, url: str) -> dict:
        """Extract article content from URL."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Try to find article title
            title = None
            if soup.find('h1'):
                title = soup.find('h1').get_text().strip()
            elif soup.find('title'):
                title = soup.find('title').get_text().strip()
            
            # Try to find main content
            content_tags = soup.find_all(['article', 'main', 'div'], class_=re.compile(r'content|article|post'))
            if content_tags:
                content = ' '.join([tag.get_text(separator=' ', strip=True) for tag in content_tags])
            else:
                # Fallback to all paragraphs
                paragraphs = soup.find_all('p')
                content = ' '.join([p.get_text(strip=True) for p in paragraphs])
            
            # Clean up whitespace
            content = re.sub(r'\s+', ' ', content).strip()
            
            # Truncate if needed
            if len(content) > self.max_length:
                content = content[:self.max_length] + "..."
            
            return {
                'title': title or 'Untitled Article',
                'content': content,
                'metadata': {'source': url, 'type': 'web'}
            }
        
        except Exception as e:
            raise ValueError(f"Failed to extract content from URL: {str(e)}")
    
    def _extract_from_file(self, filepath: str) -> dict:
        """Extract content from local file (PDF, MD, TXT)."""
        try:
            path_lower = filepath.lower()
            
            if path_lower.endswith('.pdf'):
                return self._extract_from_pdf(filepath)
            elif path_lower.endswith('.md') or path_lower.endswith('.txt'):
                return self._extract_from_text(filepath)
            else:
                raise ValueError(f"Unsupported file format: {filepath}")
        
        except Exception as e:
            raise ValueError(f"Failed to extract content from file: {str(e)}")
    
    def _extract_from_pdf(self, filepath: str) -> dict:
        """Extract text from PDF."""
        reader = PdfReader(filepath)
        
        # Extract title from metadata or filename
        title = reader.metadata.get('/Title', '') if reader.metadata else ''
        if not title:
            title = filepath.split('/')[-1].replace('.pdf', '').replace('_', ' ').title()
        
        # Extract all text
        content = ''
        for page in reader.pages:
            content += page.extract_text() + ' '
        
        content = re.sub(r'\s+', ' ', content).strip()
        
        if len(content) > self.max_length:
            content = content[:self.max_length] + "..."
        
        return {
            'title': title,
            'content': content,
            'metadata': {'source': filepath, 'type': 'pdf'}
        }
    
    def _extract_from_text(self, filepath: str) -> dict:
        """Extract content from markdown or plain text."""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try to extract title from first heading or filename
        title_match = re.match(r'^#\s+(.+)', content)
        if title_match:
            title = title_match.group(1)
        else:
            title = filepath.split('/')[-1].replace('.md', '').replace('.txt', '').replace('_', ' ').title()
        
        # Remove markdown syntax for cleaner content
        content = re.sub(r'[#*_`]', '', content)
        content = re.sub(r'\s+', ' ', content).strip()
        
        if len(content) > self.max_length:
            content = content[:self.max_length] + "..."
        
        return {
            'title': title,
            'content': content,
            'metadata': {'source': filepath, 'type': 'text'}
        }
