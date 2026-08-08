import requests
import time

URL = "http://localhost:8000/query"

questions = [
    "How many vacation days do new employees get?",
    "How many sick days do employees get?",
    "What is the learning budget?",
    "What are the core collaboration hours?",
    "How does the expense reimbursement policy work?",
    "Why might an employee prefer remote work over office work?",
    "Compare the sick leave and vacation policies and explain the differences.",
    "Explain how health benefits and dependent coverage work together.",
    "How many vacation days do new employees get?",   # repeat -> cache hit
    "What is the learning budget?",                    # repeat -> cache hit
    "What are the core collaboration hours?",          # repeat -> cache hit
]

for i, q in enumerate(questions, 1):
    try:
        r = requests.post(URL, json={"question": q}, timeout=120)
        data = r.json()
        print(f"[{i}/{len(questions)}] tier={data.get('tier'):8} "
              f"cost={data.get('cost_usd')} grounded={data.get('groundedness')}  |  {q[:45]}")
    except Exception as e:
        print(f"[{i}] ERROR: {e}")
    time.sleep(1)

print("\nDone. Check http://localhost:9090 and http://localhost:8000/metrics")