"""
Test script for document ingestion service
Tests all supported file formats
"""
from app.services.ingestion import DocumentIngestionService
import os

def test_file(filename):
    """Test ingestion for a single file"""
    print(f"\n{'='*60}")
    print(f"Testing: {filename}")
    print('='*60)
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return
    
    with open(filename, 'rb') as f:
        file_content = f.read()
    
    # Test validation
    is_valid, error = DocumentIngestionService.validate_file(filename, file_content)
    print(f"Validation: {'✅ PASS' if is_valid else '❌ FAIL'}")
    if error:
        print(f"Error: {error}")
        return
    
    # Test ingestion
    cleaned_text, error = DocumentIngestionService.ingest_document(filename, file_content)
    
    if error:
        print(f"❌ Ingestion failed: {error}")
    else:
        print(f"✅ Ingestion successful")
        print(f"Text length: {len(cleaned_text)} characters")
        print(f"\nFirst 200 characters:")
        print(cleaned_text[:200])
        print("...")

if __name__ == "__main__":
    print("Testing Document Ingestion Service")
    print("====================================")
    
    test_files = [
        "test_document.txt",
        "test_config.yaml",
        "test_data.json",
        "test_features.csv"
    ]
    
    for test_file in test_files:
        test_file(test_file)
    
    print(f"\n{'='*60}")
    print("Testing complete!")
    print('='*60)
