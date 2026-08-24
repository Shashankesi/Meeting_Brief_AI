import os
import sys
import json
import sqlite3
import time
from fastapi.testclient import TestClient

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

from app.main import app
from app.config import settings

client = TestClient(app)

mp3_path = r"c:\Users\Shashank\OneDrive\Desktop\Meeting_Brief_AI\backend\uploads\1787488559_Business_English_Conversation_Practice_Listening___Speaking_Skills_Supply_Chain_Optimization_-_Business_English_Channel__128k_.mp3"

print("MP3 Path exists:", os.path.exists(mp3_path))
print("File size:", os.path.getsize(mp3_path))

with open(mp3_path, "rb") as f:
    files = {"file": ("Business English Conversation Practice Listening & Speaking Skills Supply Chain Optimization - Business English Channel (128k).mp3", f, "audio/mpeg")}
    data = {
        "force_upload": "true"
    }
    t0 = time.time()
    url = f"{settings.API_V1_STR}/meetings/upload"
    print(f"Posting to {url}...")
    response = client.post(url, files=files, data=data)
    elapsed = time.time() - t0

print(f"\nResponse status: {response.status_code}")
res_json = response.json()

if response.status_code == 200:
    m_id = res_json.get("id")
    print(f"Created Meeting ID: {m_id}")
    print(f"Title: {res_json.get('title')}")
    print(f"Duration (s): {res_json.get('duration_seconds')}")
    print(f"Processing Time (s): {res_json.get('processing_time_seconds')}")
    print(f"Num Speakers: {res_json.get('num_speakers')}")
    print(f"Evidence Coverage Rate: {res_json.get('evidence_coverage_rate')}")
    print(f"Unsupported Claim Rate: {res_json.get('unsupported_claim_rate')}")
    print(f"Avg Confidence Score: {res_json.get('avg_confidence_score')}")
    print(f"Decisions Count: {len(res_json.get('decisions', []))}")
    print(f"Action Items Count: {len(res_json.get('action_items', []))}")
    print(f"Participants Count: {len(res_json.get('participants', []))}")
    print(f"Questions Count: {len(res_json.get('questions', []))}")
    print(f"Topics Count: {len(res_json.get('topics', []))}")
    
    print("\n--- EXECUTIVE SUMMARY ---")
    print(res_json.get("executive_summary"))
    
    print("\n--- SUGGESTED AGENDA ---")
    print(res_json.get("suggested_agenda"))
else:
    print(f"Error Response: {res_json}")
