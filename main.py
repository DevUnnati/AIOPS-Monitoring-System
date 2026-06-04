from fastapi import FastAPI
import requests

app = FastAPI()

# Replace with your values
BOT_TOKEN = "8572811336:AAHIUOorPdGC0Kqad15rj8JwzwoV4oYRY8s"
CHAT_ID = "951433247"


# Step 1: Detect the specific issue
def detect_issue(data):
    if data["pod_status"] == "CrashLoopBackOff":
        return "critical", "Pod is in CrashLoopBackOff state"
    elif data["cpu"] > 85:
        return "warning", "High CPU usage"
    elif data.get("memory", 0) > 80:
        return "warning", "High Memory usage"
    return "normal", None


# Step 2: Map issue to solution
def get_solution(issue):
    solutions = {
        "Pod is in CrashLoopBackOff state": "Check pod logs with: kubectl logs <pod-name>. Likely a config error or OOM kill.",
        "High CPU usage": "Restart the service or scale the instance horizontally.",
        "High Memory usage": "Clear application cache or increase memory limits on the pod.",
    }
    return solutions.get(issue, "Investigate logs and check recent deployments.")


# Step 3: Send enriched Telegram alert
def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, json={
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "Markdown"
        })
    except Exception as e:
        print(f"Telegram Error: {e}")


# API Endpoint
@app.post("/alert")
def alert(data: dict):
    print(f"Received data: {data}")

    severity, issue = detect_issue(data)
    print(f"Severity: {severity} | Issue: {issue}")

    if severity == "critical":
        solution = get_solution(issue)
        msg = f"""
🚨 *CRITICAL ALERT*
*Service:* {data['service']}
*Status:* {data['pod_status']}
*CPU:* {data['cpu']}%

❗ *Issue:* {issue}
💡 *Solution:* {solution}
"""
        send_telegram(msg)

    elif severity == "warning":
        solution = get_solution(issue)
        msg = f"""
⚠️ *WARNING*
*Service:* {data['service']}
*CPU:* {data['cpu']}%
*Memory:* {data.get('memory', 'N/A')}%

❗ *Issue:* {issue}
💡 *Solution:* {solution}
"""
        send_telegram(msg)

    return {"status": "processed", "severity": severity, "issue": issue}
