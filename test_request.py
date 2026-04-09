"""
Quick smoke test — fires one request at the running agent and prints the response.
Run the server first:  uvicorn agent.main:app --reload --app-dir agent
Then in another terminal: python test_request.py
"""
import httpx, json

payload = {
    "session_id": "test-session-1",
    "user_id":    "user-123",
    "message":    "How is my recovery looking today?",
    "watch_data": {
        "recorded_at": "2026-04-06T08:00:00",
        "heart": {
            "resting_heart_rate":     58.0,
            "heart_rate_variability": 72.0,
            "heart_rate":             62.0
        },
        "sleep": {
            "total_duration_hours":  7.5,
            "deep_sleep_hours":      1.8,
            "rem_sleep_hours":       1.6,
            "awake_duration_hours":  0.5,
            "sleep_score":           81.0,
            "bedtime_start":         "2026-04-05T23:00:00",
            "wake_time_end":         "2026-04-06T07:00:00"
        },
        "activity": {
            "step_count":            9200,
            "active_energy_burned":  420.0,
            "exercise_time_minutes": 35.0,
            "stand_hours":           10
        }
    }
}

resp = httpx.post("http://localhost:8000/chat", json=payload, timeout=30)
resp.raise_for_status()
print(json.dumps(resp.json(), indent=2))
