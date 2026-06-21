"""
Comprehensive demonstration of Task 3 - Document Ingestion Service
Shows validation, extraction, and cleaning for all supported file types
"""
from app.services.ingestion import DocumentIngestionService
import os

print("="*80)
print("TASK 3 DEMONSTRATION - Document Ingestion Service")
print("="*80)

# Test 1: File validation
print("\n[TEST 1: FILE VALIDATION]")
print("-" * 80)

# Valid file
valid_result, error = DocumentIngestionService.validate_file("test.pdf", b"sample content")
print(f"✅ Valid PDF file: {valid_result}, Error: {error}")

# Invalid extension
invalid_result, error = DocumentIngestionService.validate_file("test.exe", b"content")
print(f"❌ Invalid extension (.exe): Valid={invalid_result}, Error: {error}")

# Empty file
empty_result, error = DocumentIngestionService.validate_file("test.txt", b"")
print(f"❌ Empty file: Valid={empty_result}, Error: {error}")

# File too large (> 10MB)
large_content = b"x" * (11 * 1024 * 1024)  # 11MB
large_result, error = DocumentIngestionService.validate_file("large.pdf", large_content)
print(f"❌ File too large (11MB): Valid={large_result}, Error: {error[:80]}...")

# Test 2: Text extraction and cleaning
print("\n[TEST 2: TEXT EXTRACTION & CLEANING]")
print("-" * 80)

# TXT file
txt_content = b"""This   is    a    test   document.

It    has    excessive   whitespace.


Too many blank lines above.

End of document."""

txt_text, error = DocumentIngestionService.ingest_document("test.txt", txt_content)
print("\n✅ TXT File:")
print(f"   Raw length: {len(txt_content)} bytes")
print(f"   Cleaned length: {len(txt_text)} chars")
print(f"   Extracted text:\n{txt_text}")

# JSON file
json_content = b"""{
  "name": "Test Document",
  "type": "JSON",
  "features": ["validation", "extraction", "cleaning"]
}"""

json_text, error = DocumentIngestionService.ingest_document("test.json", json_content)
print("\n✅ JSON File:")
print(f"   Cleaned text:\n{json_text}")

# CSV file (using pandas)
csv_content = b"""Name,Role,Status
Document Upload,Backend,Complete
Text Extraction,Service,Complete
Chunking,Service,Pending"""

csv_text, error = DocumentIngestionService.ingest_document("test.csv", csv_content)
print("\n✅ CSV File:")
print(f"   Cleaned text:\n{csv_text[:200]}...")

# YAML file
yaml_content = b"""project: GenAI Assistant
version: 1.0
features:
  - upload
  - extract
  - clean"""

yaml_text, error = DocumentIngestionService.ingest_document("test.yaml", yaml_content)
print("\n✅ YAML File:")
print(f"   Cleaned text:\n{yaml_text}")

# Test 3: Error handling
print("\n[TEST 3: ERROR HANDLING]")
print("-" * 80)

# Unsupported format
result, error = DocumentIngestionService.ingest_document("test.docx", b"content")
print(f"❌ Unsupported format (.docx): Error: {error}")

# Invalid JSON
invalid_json = b"{ invalid json content"
result, error = DocumentIngestionService.ingest_document("bad.json", invalid_json)
print(f"❌ Invalid JSON: Error: {error}")

# Invalid YAML
invalid_yaml = b"invalid: yaml: : content"
result, error = DocumentIngestionService.ingest_document("bad.yaml", invalid_yaml)
print(f"❌ Invalid YAML: Error: {error}")

print("\n" + "="*80)
print("TASK 3 DEMONSTRATION COMPLETE")
print("="*80)
print("\nKey Features Demonstrated:")
print("  ✅ File type validation (PDF, TXT, CSV, Excel, JSON, YAML)")
print("  ✅ File size validation (10MB max)")
print("  ✅ Empty file detection")
print("  ✅ Text extraction from multiple formats")
print("  ✅ Text cleaning (whitespace, blank lines)")
print("  ✅ Error handling with clear messages")
print("  ✅ No crashes - all errors handled gracefully")
