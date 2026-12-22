import json
import os
import urllib.request
from datetime import datetime, timedelta

API_KEY = os.environ.get("GARMIN_API_KEY")
if not API_KEY:
  raise RuntimeError("Missing GARMIN_API_KEY environment variable")

BASE_URL = "https://personal.connectapi.garmin.com"

# 1. Exchange Personal API Key for a 24h access token
token_url = (
    f"{BASE_URL}/personalapitoken-service/personal-api/personal-api-key/token"
)
token_req = urllib.request.Request(
    token_url,
    method="POST",
    headers={
        "Authorization": f"ApiKey {API_KEY}",
        "Accept": "*/*",
        "User-Agent": "python-urllib/3.11",
    },
)

with urllib.request.urlopen(token_req) as resp:
  raw_token = resp.read().decode("utf-8").strip()
  try:
    token_data = json.loads(raw_token)
    access_token = (
        token_data.get("access_token")
        or token_data.get("token")
        or raw_token
    )
  except json.JSONDecodeError:
    access_token = raw_token

# 2. Fetch recent activities (last 30 days)
start_date = (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d")
end_date = datetime.utcnow().strftime("%Y-%m-%d")
activities_url = (
    f"{BASE_URL}/activitylist-service/activities/search/activities"
    f"?start=0&limit=30&startDate={start_date}&endDate={end_date}"
)

req = urllib.request.Request(
    activities_url,
    headers={
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "User-Agent": "python-urllib/3.11",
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
