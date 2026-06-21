"""
Quick test of the /ask-question API endpoint with Task 7 RAG pipeline
"""
import requests
import json

print("="*80)
print("Testing /ask-question API Endpoint (Task 7 RAG Pipeline)")
print("="*80)

# Test the API endpoint
url = "http://localhost:8000/api/ask-question"

test_questions = [
    "What is the GenAI Document Assistant?",
    "What features are available?",
    "What technologies are mentioned?"
]

for i, question in enumerate(test_questions, 1):
    print(f"\n\nTest {i}: {question}")
    print("-" * 80)
    
    try:
        response = requests.post(
            url,
            json={"question": question},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Status: {response.status_code}")
            print(f"\nQuestion: {result['question']}")
            print(f"\nAnswer:\n{result['answer']}")
            
            if result.get('sources'):
                print(f"\nSources ({len(result['sources'])}):")
                for source in result['sources']:
                    print(f"  - {source}")
        else:
            print(f"❌ Error: Status {response.status_code}")
            print(f"   Response: {response.text}")
    
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")

print("\n\n" + "="*80)
print("API Test Complete")
print("="*80)
