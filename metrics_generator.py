import random
import time
import requests

while True:
    data = {
        "service": "auth-service",
        "cpu": random.randint(50, 100),
        "memory": random.randint(50, 95),
        "pod_status": random.choice(["Running", "CrashLoopBackOff"]),
    }

    try:
        response = requests.post("http://localhost:8000/alert", json=data)
        print(f"Sent: {data} | Response: {response.json()}")
    except Exception as e:
        print(f"Error sending data: {e}")

    time.sleep(5)
