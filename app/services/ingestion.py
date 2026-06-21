"""
Document ingestion service - handles file validation and text extraction
Supports: PDF, TXT, CSV, Excel, JSON, YAML
"""
import os
import json
from typing import Tuple, Optional
from io import BytesIO
import pypdf
import pandas as pd
import yaml


class DocumentIngestionService:
    """
    Service for validating and extracting text from various document formats
    """
    
    # Maximum file size: 10MB
    MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
    
    # Supported file extensions
    SUPPORTED_EXTENSIONS = {
        '.pdf', '.txt', 
        '.csv', '.xlsx', '.xls',
        '.json', '.yaml', '.yml'
    }
    
    @staticmethod
    def validate_file(filename: str, file_content: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate file type and size
        
        Args:
            filename: Name of the file
            file_content: File content as bytes
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if filename exists
        if not filename or not filename.strip():
            return False, "Filename cannot be empty"
        
        # Check file extension
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in DocumentIngestionService.SUPPORTED_EXTENSIONS:
            supported = ', '.join(sorted(DocumentIngestionService.SUPPORTED_EXTENSIONS))
            return False, f"Unsupported file type '{file_ext}'. Supported types: {supported}"
        
        # Check if file is empty
        if not file_content or len(file_content) == 0:
            return False, "File is empty"
        
        # Check file size
        file_size = len(file_content)
        if file_size > DocumentIngestionService.MAX_FILE_SIZE_BYTES:
            max_size_mb = DocumentIngestionService.MAX_FILE_SIZE_BYTES / (1024 * 1024)
            actual_size_mb = file_size / (1024 * 1024)
            return False, f"File size ({actual_size_mb:.2f}MB) exceeds maximum allowed size ({max_size_mb}MB)"
        
        return True, None
    
    @staticmethod
    def extract_text(filename: str, file_content: bytes) -> Tuple[str, Optional[str]]:
        """
        Extract text from document based on file type
        
        Args:
            filename: Name of the file
            file_content: File content as bytes
            
        Returns:
            Tuple of (extracted_text, error_message)
        """
        file_ext = os.path.splitext(filename)[1].lower()
        
        try:
            if file_ext == '.pdf':
                return DocumentIngestionService._extract_pdf(file_content)
            elif file_ext == '.txt':
                return DocumentIngestionService._extract_txt(file_content)
            elif file_ext in ['.csv']:
                return DocumentIngestionService._extract_csv(file_content)
            elif file_ext in ['.xlsx', '.xls']:
                return DocumentIngestionService._extract_excel(file_content)
            elif file_ext == '.json':
                return DocumentIngestionService._extract_json(file_content)
            elif file_ext in ['.yaml', '.yml']:
                return DocumentIngestionService._extract_yaml(file_content)
            else:
                return "", f"Unsupported file extension: {file_ext}"
        
        except Exception as e:
            return "", f"Error extracting text from {file_ext} file: {str(e)}"
    
    @staticmethod
    def _extract_pdf(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from PDF file"""
        try:
            pdf_file = BytesIO(file_content)
            pdf_reader = pypdf.PdfReader(pdf_file)
            
            if len(pdf_reader.pages) == 0:
                return "", "PDF file has no pages"
            
            text_parts = []
            for page_num, page in enumerate(pdf_reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            
            full_text = "\n\n".join(text_parts)
            
            if not full_text.strip():
                return "", "PDF file contains no extractable text"
            
            return full_text, None
        
        except Exception as e:
            return "", f"Failed to parse PDF: {str(e)}"
    
    @staticmethod
    def _extract_txt(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from TXT file"""
        try:
            # Try UTF-8 first, then fallback to other encodings
            encodings = ['utf-8', 'latin-1', 'cp1252']
            
            for encoding in encodings:
                try:
                    text = file_content.decode(encoding)
                    if text.strip():
                        return text, None
                    else:
                        return "", "Text file is empty or contains only whitespace"
                except UnicodeDecodeError:
                    continue
            
            return "", "Unable to decode text file with supported encodings"
        
        except Exception as e:
            return "", f"Failed to parse text file: {str(e)}"
    
    @staticmethod
    def _extract_csv(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from CSV file"""
        try:
            # Read CSV into DataFrame
            csv_file = BytesIO(file_content)
            df = pd.read_csv(csv_file)
            
            if df.empty:
                return "", "CSV file is empty"
            
            # Convert DataFrame to readable text format
            text_parts = []
            
            # Add column headers
            text_parts.append("Columns: " + ", ".join(df.columns.astype(str)))
            text_parts.append("")
            
            # Add rows
            for idx, row in df.iterrows():
                row_text = " | ".join([f"{col}: {val}" for col, val in row.items()])
                text_parts.append(row_text)
            
            full_text = "\n".join(text_parts)
            return full_text, None
        
        except Exception as e:
            return "", f"Failed to parse CSV: {str(e)}"
    
    @staticmethod
    def _extract_excel(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from Excel file"""
        try:
            # Read Excel into DataFrame
            excel_file = BytesIO(file_content)
            
            # Read all sheets
            excel_data = pd.read_excel(excel_file, sheet_name=None, engine='openpyxl')
            
            if not excel_data:
                return "", "Excel file has no sheets"
            
            text_parts = []
            
            for sheet_name, df in excel_data.items():
                text_parts.append(f"=== Sheet: {sheet_name} ===")
                text_parts.append("")
                
                if df.empty:
                    text_parts.append("(empty sheet)")
                    text_parts.append("")
                    continue
                
                # Add column headers
                text_parts.append("Columns: " + ", ".join(df.columns.astype(str)))
                text_parts.append("")
                
                # Add rows
                for idx, row in df.iterrows():
                    row_text = " | ".join([f"{col}: {val}" for col, val in row.items()])
                    text_parts.append(row_text)
                
                text_parts.append("")
            
            full_text = "\n".join(text_parts)
            
            if not full_text.strip():
                return "", "Excel file contains no data"
            
            return full_text, None
        
        except Exception as e:
            return "", f"Failed to parse Excel: {str(e)}"
    
    @staticmethod
    def _extract_json(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from JSON file"""
        try:
            # Parse JSON
            json_data = json.loads(file_content.decode('utf-8'))
            
            # Convert JSON to readable text format
            # Pretty print with indentation
            text = json.dumps(json_data, indent=2, ensure_ascii=False)
            
            if not text.strip():
                return "", "JSON file is empty"
            
            return text, None
        
        except json.JSONDecodeError as e:
            return "", f"Invalid JSON format: {str(e)}"
        except Exception as e:
            return "", f"Failed to parse JSON: {str(e)}"
    
    @staticmethod
    def _extract_yaml(file_content: bytes) -> Tuple[str, Optional[str]]:
        """Extract text from YAML file"""
        try:
            # Parse YAML
            yaml_data = yaml.safe_load(file_content.decode('utf-8'))
            
            if yaml_data is None:
                return "", "YAML file is empty"
            
            # Convert YAML to readable text format
            # Pretty print with indentation
            text = yaml.dump(yaml_data, default_flow_style=False, allow_unicode=True, indent=2)
            
            if not text.strip():
                return "", "YAML file is empty"
            
            return text, None
        
        except yaml.YAMLError as e:
            return "", f"Invalid YAML format: {str(e)}"
        except Exception as e:
            return "", f"Failed to parse YAML: {str(e)}"
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted text - remove excessive whitespace and junk characters
        while preserving meaningful content
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Split into lines
        lines = text.split('\n')
        
        # Clean each line
        cleaned_lines = []
        for line in lines:
            # Strip leading/trailing whitespace
            line = line.strip()
            
            # Replace multiple spaces with single space
            line = ' '.join(line.split())
            
            # Keep the line (even if empty, to preserve paragraph breaks)
            cleaned_lines.append(line)
        
        # Join lines back together
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Remove excessive blank lines (more than 2 consecutive)
        while '\n\n\n' in cleaned_text:
            cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
        
        # Remove leading/trailing whitespace from entire text
        cleaned_text = cleaned_text.strip()
        
        return cleaned_text
    
    @staticmethod
    def ingest_document(filename: str, file_content: bytes) -> Tuple[str, Optional[str]]:
        """
        Complete document ingestion pipeline: validate → extract → clean
        
        Args:
            filename: Name of the file
            file_content: File content as bytes
            
        Returns:
            Tuple of (cleaned_text, error_message)
        """
        # Step 1: Validate
        is_valid, error = DocumentIngestionService.validate_file(filename, file_content)
        if not is_valid:
            return "", error
        
        # Step 2: Extract
        raw_text, error = DocumentIngestionService.extract_text(filename, file_content)
        if error:
            return "", error
        
        # Step 3: Clean
        cleaned_text = DocumentIngestionService.clean_text(raw_text)
        
        if not cleaned_text:
            return "", "File processed but contains no meaningful text content"
        
        return cleaned_text, None
