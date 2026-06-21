"""
Quick test of agent endpoint
"""
import requests

print("Testing /agent-status endpoint...")
try:
    response = requests.get("http://localhost:8000/api/agent-status", timeout=5)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("Response:")
        import json
        print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*60)
print("Testing /ask-agent endpoint...")
try:
    response = requests.post(
        "http://localhost:8000/api/ask-agent",
        json={"question": "What technologies are mentioned in the documents?"},
        timeout=30
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"\nQuestion: {result['question']}")
        print(f"Agent Type: {result['agent_type']}")
        print(f"Answer preview: {result['answer'][:200]}...")
        print(f"Reasoning steps: {len(result.get('reasoning_steps', []))}")
        print(f"Sources: {result.get('sources', [])}")
except Exception as e:
    print(f"Error: {e}")
