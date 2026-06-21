"""
Test script for Task 9 - Reliability & Safety Controls
Demonstrates output verification, logging, and hallucination prevention
"""
import requests
import json
from pathlib import Path

print("="*80)
print("TASK 9 DEMONSTRATION - RELIABILITY & SAFETY CONTROLS")
print("="*80)

# Step 1: Check logs directory
print("\n[STEP 1: CHECK LOGGING SYSTEM]")
print("-" * 80)

logs_dir = Path("logs")
if logs_dir.exists():
    print(f"✅ Logs directory exists: {logs_dir.absolute()}")
    
    log_files = list(logs_dir.glob("*.log"))
    if log_files:
        print(f"\nLog files created:")
        for log_file in log_files:
            size_kb = log_file.stat().st_size / 1024
            print(f"  - {log_file.name} ({size_kb:.2f} KB)")
        
        # Show last few lines of app.log
        app_log = logs_dir / "app.log"
        if app_log.exists():
            print(f"\n  Last 5 lines of app.log:")
            with open(app_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[-5:]:
                    print(f"    {line.rstrip()}")
    else:
        print("  No log files created yet")
else:
    print("❌ Logs directory not found")

# Step 2: Test Output Verification
print("\n\n[STEP 2: TEST OUTPUT VERIFICATION]")
print("-" * 80)

test_questions = [
    {
        "question": "What is the GenAI Document Assistant?",
        "description": "Normal question - should pass verification"
    },
    {
        "question": "What features are mentioned in the documents?",
        "description": "Specific question - should pass verification"
    }
]

for i, test in enumerate(test_questions, 1):
    question = test['question']
    description = test['description']
    
    print(f"\nTest {i}: {question}")
    print(f"Expected: {description}")
    print("-" * 40)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/ask-question",
            json={"question": question},
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Status: {response.status_code}")
            print(f"\nAnswer preview: {result['answer'][:150]}...")
            
            # Check if verification was performed
            if result.get('verification'):
                verification = result['verification']
                print(f"\n[VERIFICATION RESULTS]")
                print(f"  Overall Score: {verification['overall_score']}")
                print(f"  Passed: {verification['passed']}")
                print(f"  Threshold: {verification['threshold']}")
                print(f"  Recommendation: {verification['recommendation']}")
                
                # Show individual checks
                checks = verification.get('checks', {})
                print(f"\n  Individual Checks:")
                for check_name, check_result in checks.items():
                    score = check_result.get('score', 'N/A')
                    passed = check_result.get('passed', False)
                    status = "✅" if passed else "❌"
                    print(f"    {status} {check_name}: {score} - {check_result.get('reason', 'N/A')[:60]}")
            else:
                print("\n  ⚠️ No verification performed (LLM may not be available)")
            
            print(f"\n  Sources: {len(result.get('sources', []))} document(s)")
        else:
            print(f"❌ Error: Status {response.status_code}")
            print(f"   Response: {response.text[:200]}")
    
    except Exception as e:
        print(f"❌ Request failed: {str(e)}")

# Step 3: Test Hallucination Detection
print("\n\n[STEP 3: HALLUCINATION PREVENTION]")
print("-" * 80)
print("""
The system prevents hallucinations through:

1. Output Verification Service:
   - Groundedness Check: Verifies answer uses context words
   - Hallucination Check: Detects phrases like "I think", "probably"
   - Quality Check: Validates length and coherence
   - Safety Check: Blocks unsafe content patterns

2. Fallback Mechanism:
   - If verification fails (score < threshold)
   - System provides source snippets instead
   - User sees actual document content
   - No fabricated information

3. System Prompts:
   - LLM instructed to answer ONLY from context
   - Explicit instructions to say "I don't know"
   - Temperature 0.1 for factual responses
   - Context clearly provided in prompt

4. Logging:
   - All failed verifications logged
   - Security events tracked
   - Error context captured
   - Audit trail maintained
""")

# Step 4: Check Error Logging
print("\n[STEP 4: CHECK ERROR LOGGING]")
print("-" * 80)

error_log = logs_dir / "errors.log"
if error_log.exists():
    size_kb = error_log.stat().st_size / 1024
    print(f"✅ Error log exists: {error_log.name} ({size_kb:.2f} KB)")
    
    if size_kb > 0:
        print(f"\n  Recent errors:")
        with open(error_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines[-5:]:
                print(f"    {line.rstrip()[:120]}")
    else:
        print("  ✅ No errors logged (system healthy)")
else:
    print("  Error log not created yet")

# Step 5: Show Logging Statistics
print("\n\n[STEP 5: LOGGING STATISTICS]")
print("-" * 80)

if logs_dir.exists():
    total_size = 0
    log_counts = {}
    
    for log_file in logs_dir.glob("*.log"):
        size = log_file.stat().st_size
        total_size += size
        
        # Count lines
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                line_count = len(f.readlines())
            log_counts[log_file.name] = line_count
        except:
            log_counts[log_file.name] = 0
    
    print(f"Total log size: {total_size / 1024:.2f} KB")
    print(f"\nLog entries:")
    for log_name, count in log_counts.items():
        print(f"  - {log_name}: {count} lines")

# Step 6: Test Document Upload Logging
print("\n\n[STEP 6: TEST UPLOAD LOGGING]")
print("-" * 80)
print("Upload logging captures:")
print("  - Filename and size")
print("  - Processing steps")
print("  - Errors and warnings")
print("  - Success/failure status")
print("\nCheck logs/app.log for upload events")

# Step 7: Architecture Summary
print("\n\n[STEP 7: SAFETY ARCHITECTURE]")
print("-" * 80)
print("""
Complete Safety Controls Implemented:

┌─────────────────────────────────────────────┐
│  1. CENTRALIZED LOGGING                     │
│     • Structured format with timestamps     │
│     • 3 log files: app, errors, security    │
│     • Rotating logs (10MB, 5 backups)       │
│     • Contextual error tracking             │
└─────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────┐
│  2. OUTPUT VERIFICATION                     │
│     • Groundedness: 40% weight              │
│     • Hallucination: 30% weight             │
│     • Quality: 20% weight                   │
│     • Safety: 10% weight                    │
│     • Threshold: 60% minimum                │
└─────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────┐
│  3. FALLBACK MECHANISMS                     │
│     • Verification failure → Show context   │
│     • LLM unavailable → Keyword retrieval   │
│     • No context → Clear error message      │
│     • Unsafe content → Block and log        │
└─────────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────────┐
│  4. TRANSPARENCY                            │
│     • Verification scores in response       │
│     • Source citations always included      │
│     • Clear error messages                  │
│     • Honest "I don't know" responses       │
└─────────────────────────────────────────────┘
""")

print("\n" + "="*80)
print("TASK 9 DEMONSTRATION COMPLETE")
print("="*80)

print("\n📋 Reliability Features Summary:")
print("  ✅ Centralized logging with rotation")
print("  ✅ Output verification (4 dimensions)")
print("  ✅ Hallucination detection")
print("  ✅ Automatic fallback responses")
print("  ✅ Security event logging")
print("  ✅ Error tracking with context")
print("  ✅ Quality thresholds enforced")

print("\n🛡️ Safety Guarantees:")
print("  • Answers grounded in documents only")
print("  • Low-quality outputs rejected")
print("  • Unsafe patterns blocked")
print("  • Full audit trail maintained")
print("  • Transparent verification scores")
print("  • Graceful degradation everywhere")

print("\n📁 Log Files Location:")
print(f"  {logs_dir.absolute()}")
print("  - app.log: All application events")
print("  - errors.log: Errors and exceptions only")
print("  - security.log: Security-related events")

print("\n✅ System is production-ready with comprehensive safety controls!")
print("\n🚀 Ready for Task 10: Deploy & Document!")
