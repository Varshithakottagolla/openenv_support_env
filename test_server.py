import requests
import time
import subprocess
import os

proc = subprocess.Popen(["uvicorn", "app:app", "--host", "127.0.0.1", "--port", "7860"])
time.sleep(2) # let it start

try:
    print("Resetting Env (Task 1)...")
    res = requests.post("http://127.0.0.1:7860/reset", json={"task_id": "1"})
    print("Reset Response:", res.json())
    
    print("Action Route...")
    res = requests.post("http://127.0.0.1:7860/step", json={"action": {"action_type": "route", "ticket_id": "T001", "department": "IT Support"}})
    print("Step Response:", res.json())
    
    print("Checking State...")
    res = requests.get("http://127.0.0.1:7860/state")
    print("State:", res.json())
finally:
    proc.terminate()
    proc.wait()
