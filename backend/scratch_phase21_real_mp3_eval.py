import os
import sys
import json
import time
from fastapi.testclient import TestClient

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

from app.main import app
from app.config import settings
from app.database import SessionLocal
from app.models import Meeting

client = TestClient(app)

real_mp3_path = r"c:\Users\Shashank\OneDrive\Desktop\Meeting_Brief_AI\backend\uploads\1787490419_Sec_Growth_DataScience_staff_meeting_Sep_14_2022_-_GitLab_Unfiltered__128k_.mp3"

print("================================================================")
print("PHASE 21 REAL MP3 EVALUATION — GitLab DataScience Staff Meeting")
print("================================================================")
print("Audio Path:", real_mp3_path)
print("Exists:", os.path.exists(real_mp3_path))
print("File Size:", os.path.getsize(real_mp3_path) if os.path.exists(real_mp3_path) else 0)

with open(real_mp3_path, "rb") as f:
    files = {"file": ("Sec Growth DataScience staff meeting Sep 14 2022 - GitLab Unfiltered (128k).mp3", f, "audio/mpeg")}
    data = {"force_upload": "true"}
    
    print("\nExecuting live upload and transcription pipeline...")
    t0 = time.time()
    response = client.post(f"{settings.API_V1_STR}/meetings/upload", files=files, data=data)
    elapsed = time.time() - t0

print(f"\nResponse status: {response.status_code}")
res_json = response.json()

if response.status_code == 200:
    m_id = res_json.get("id")
    print(f"\n=== PROCESSED MEETING ID: {m_id} ===")
    print(f"Title: {res_json.get('title')}")
    print(f"Duration (s): {res_json.get('duration_seconds')}")
    print(f"Processing Time (s): {res_json.get('processing_time_seconds')}")
    print(f"Evidence Coverage Rate: {res_json.get('evidence_coverage_rate')}%")
    print(f"Unsupported Claim Rate: {res_json.get('unsupported_claim_rate')}%")
    print(f"Avg Evidence Confidence: {round(res_json.get('avg_confidence_score', 0) * 100)}%")
    
    val_tel = res_json.get("validation_telemetry") or {}
    print("\n--- PHASE 21 VALIDATION TELEMETRY ---")
    print(f"Candidate Actions: {val_tel.get('candidate_actions_count')}")
    print(f"Verified Actions: {val_tel.get('verified_actions_count')}")
    print(f"Needs Review Actions: {val_tel.get('needs_review_actions_count')}")
    print(f"Rejected Actions: {val_tel.get('rejected_actions_count')}")
    print(f"Action Error Breakdown: {val_tel.get('action_error_breakdown')}")
    
    print(f"\nCandidate Decisions: {val_tel.get('candidate_decisions_count')}")
    print(f"Verified Decisions: {val_tel.get('verified_decisions_count')}")
    print(f"Needs Review Decisions: {val_tel.get('needs_review_decisions_count')}")
    print(f"Rejected Decisions: {val_tel.get('rejected_decisions_count')}")
    print(f"Decision Error Breakdown: {val_tel.get('decision_error_breakdown')}")
    
    print("\n--- SAMPLE FILTERED/REJECTED ITEMS ---")
    rejected_actions = [a for a in res_json.get("action_items", []) if a.get("validation_status", "").startswith("REJECTED_")]
    for ra in rejected_actions[:5]:
        print(f"❌ [{ra.get('validation_status')}]: \"{ra.get('task')}\"")
        print(f"   Reason: {ra.get('validation_reason')}")
        
    print("\n--- VERIFIED ACTION ITEMS ---")
    verified_actions = [a for a in res_json.get("action_items", []) if a.get("validation_status") in ("VERIFIED_ACTION", "LIKELY_ACTION")]
    if verified_actions:
        for va in verified_actions:
            print(f"✅ \"{va.get('task')}\"")
            print(f"   Owner: {va.get('owner')} | Due: {va.get('deadline')} | Status: {va.get('validation_status')}")
    else:
        print("No verified action items were identified (conversational noise correctly filtered).")

    print("\n--- VERIFIED DECISIONS ---")
    verified_decisions = [d for d in res_json.get("decisions", []) if d.get("validation_status") in ("VERIFIED_DECISION", "LIKELY_DECISION")]
    if verified_decisions:
        for vd in verified_decisions:
            print(f"✅ \"{vd.get('decision')}\" (Speaker: {vd.get('speaker_name')})")
    else:
        print("No verified decisions were identified.")

    print("\n--- STRUCTURED EXECUTIVE SUMMARY ---")
    struct_sum = res_json.get("structured_summary") or {}
    print("Glance:", struct_sum.get("meeting_at_glance"))
    print("\nMarkdown Summary:\n", res_json.get("executive_summary"))
    print("\nSuggested Agenda:\n", res_json.get("suggested_agenda"))
else:
    print(f"Error: {res_json}")
