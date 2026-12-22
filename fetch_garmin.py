import json
import os
import urllib.request
from datetime import datetime, timedelta

API_KEY = os.environ.get("GARMIN_API_KEY")
if not API_KEY:
  raise RuntimeError("Missing GARMIN_API_KEY environment variable")

# 1. Exchange Personal API Key for a 24h Bearer token (Garmin Personal API)
token_req = urllib.request.Request(
    "https://personalapi.garmin.com/oauth/token",
    method="POST",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    },
)

try:
  with urllib.request.urlopen(token_req) as resp:
    token_data = json.loads(resp.read().decode("utf-8"))
    access_token = token_data.get("access_token", API_KEY)
except Exception:
  # Fallback in case the endpoint accepts the Personal API Key directly
  access_token = API_KEY

# 2. Fetch activities from the last 30 days
start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
end_date = datetime.utcnow().strftime("%Y-%m-%d")
activities_url = f"https://personalapi.garmin.com/api/v1/activities?startDate={start_date}&endDate={end_date}&limit=30"

req = urllib.request.Request(
    activities_url,
    headers={
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
    },
)

with urllib.request.urlopen(req) as resp:
  raw_activities = json.loads(resp.read().decode("utf-8"))

# 3. Save formatted JSON for the dashboard
with open("runs.json", "w", encoding="utf-8") as f:
  json.dump(raw_activities, f, ensure_ascii=False, indent=2)

print(
    f"Saved {len(raw_activities) if isinstance(raw_activities, list) else 1}"
    " records to runs.json"
)
