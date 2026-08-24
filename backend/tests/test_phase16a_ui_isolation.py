import pytest
from io import BytesIO
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app.models import Meeting, Participant, TranscriptSegment, Decision, ActionItem
from app.services.extractor import (
    extract_structured_information,
    _extract_action_items_from_segments,
    _extract_decisions_from_segments,
    classify_transcript_segment
)

client = TestClient(app)

from app.database import SessionLocal

# ---------------------------------------------------------------------------
# Test 1: User mode meeting query strictly excludes Demo & Research dataset meetings
# ---------------------------------------------------------------------------
def test_user_meeting_list_excludes_demo_and_research():
    db = SessionLocal()
    try:
        # Clean up any leftover test uploads from previous runs
        db.query(Meeting).filter(Meeting.title == "Quarterly Security Review").delete()
        db.commit()
    finally:
        db.close()
    
    response = client.get("/api/v1/meetings?mode=user")
    assert response.status_code == 200
    user_meetings = response.json()
    
    for m in user_meetings:
        assert m["is_demo"] is False
        assert m["dataset_tag"] == "User Upload"

# ---------------------------------------------------------------------------
# Test 2: Demo mode meeting query strictly returns Demo meetings
# ---------------------------------------------------------------------------
def test_demo_mode_meeting_query_isolation():
    response = client.get("/api/v1/meetings?mode=demo")
    assert response.status_code == 200
    demo_meetings = response.json()
    assert len(demo_meetings) > 0
    for m in demo_meetings:
        assert m["is_demo"] is True or m["dataset_tag"] == "Demo Dataset"

# ---------------------------------------------------------------------------
# Test 3: Research mode meeting query returns Verified Benchmark meetings
# ---------------------------------------------------------------------------
def test_research_mode_meeting_query_isolation():
    response = client.get("/api/v1/meetings?mode=research")
    assert response.status_code == 200
    research_meetings = response.json()
    assert len(research_meetings) > 0
    for m in research_meetings:
        assert m.get("dataset_split") is not None or m["dataset_tag"] == "Research Benchmark"
        assert m["is_demo"] is False

# ---------------------------------------------------------------------------
# Test 4: Summary statement is NOT incorrectly converted into an Action Item
# ---------------------------------------------------------------------------
def test_summary_statement_not_promoted_to_action_item():
    summary_segment = {
        "segment_index": 12,
        "speaker_id": "Speaker 1",
        "speaker_name": "Rahul (Lead Architect)",
        "timestamp_start": "00:09:00",
        "timestamp_end": "00:09:20",
        "original_text": "Perfect. To summarize: PostgreSQL migration is approved, Rahul and Shashank will coordinate staging scripts for Friday, and we will reconvene on Wednesday for the payment webhook sync.",
        "clean_text": "Perfect. To summarize: PostgreSQL migration is approved, Rahul and Shashank will coordinate staging scripts for Friday, and we will reconvene on Wednesday for the payment webhook sync."
    }
    
    # Test classifier
    category = classify_transcript_segment(summary_segment["clean_text"])
    assert category == "Summary Statement"
    
    # Test action item extractor
    extracted_actions = _extract_action_items_from_segments([summary_segment])
    assert len(extracted_actions) == 0, f"Summary statement was erroneously extracted as action item: {extracted_actions}"

# ---------------------------------------------------------------------------
# Test 5: Summary statement is NOT incorrectly converted into a duplicate Decision
# ---------------------------------------------------------------------------
def test_summary_statement_not_promoted_to_decision():
    summary_segment = {
        "segment_index": 12,
        "speaker_id": "Speaker 1",
        "speaker_name": "Rahul (Lead Architect)",
        "timestamp_start": "00:09:00",
        "timestamp_end": "00:09:20",
        "original_text": "Perfect. To summarize: PostgreSQL migration is approved, Rahul and Shashank will coordinate staging scripts for Friday, and we will reconvene on Wednesday for the payment webhook sync.",
        "clean_text": "Perfect. To summarize: PostgreSQL migration is approved, Rahul and Shashank will coordinate staging scripts for Friday, and we will reconvene on Wednesday for the payment webhook sync."
    }
    
    extracted_decisions = _extract_decisions_from_segments([summary_segment])
    assert len(extracted_decisions) == 0, f"Summary statement was erroneously extracted as decision: {extracted_decisions}"

# ---------------------------------------------------------------------------
# Test 6: Unspecified owner and deadline default safely without fabrication
# ---------------------------------------------------------------------------
def test_unspecified_owner_and_deadline_defaults():
    unassigned_segment = {
        "segment_index": 4,
        "speaker_id": "Speaker 2",
        "speaker_name": "Alex",
        "timestamp_start": "00:03:00",
        "timestamp_end": "00:03:15",
        "original_text": "Someone should prepare the staging benchmark documentation.",
        "clean_text": "Someone should prepare the staging benchmark documentation."
    }
    
    extracted = _extract_action_items_from_segments([unassigned_segment])
    assert len(extracted) == 1
    assert extracted[0]["owner"] in ["Alex", "Not specified"]
    assert extracted[0]["deadline"] == "Not specified"

# ---------------------------------------------------------------------------
# Test 7: User upload sets is_demo=False and dataset_tag="User Upload"
# ---------------------------------------------------------------------------
def test_user_upload_provenance_tagging():
    transcript_content = (
        "[00:00:10] Alice: Welcome everyone to the quarterly security review.\n"
        "[00:01:00] Bob: We have decided to enforce multi-factor authentication across all engineering accounts.\n"
        "[00:02:15] Charlie: I will update the IAM roles by next Friday."
    )
    
    file_payload = {
        "file": ("security_review.txt", BytesIO(transcript_content.encode("utf-8")), "text/plain")
    }
    data_payload = {
        "title": "Quarterly Security Review",
        "llm_provider_name": "offline_heuristic"
    }
    
    response = client.post("/api/v1/meetings/upload", files=file_payload, data=data_payload)
    assert response.status_code == 200
    created_meeting = response.json()
    
    assert created_meeting["title"] == "Quarterly Security Review"
    assert created_meeting["is_demo"] is False
    assert created_meeting["dataset_tag"] == "User Upload"
    assert created_meeting["status"] == "completed"
    assert len(created_meeting["decisions"]) >= 1
    assert len(created_meeting["action_items"]) >= 1

# ---------------------------------------------------------------------------
# Test 8: Empty / Corrupted file upload returns proper diagnostic error
# ---------------------------------------------------------------------------
def test_empty_file_upload_rejection():
    file_payload = {
        "file": ("empty_transcript.txt", BytesIO(b"   \n\n  "), "text/plain")
    }
    data_payload = {
        "title": "Empty Meeting"
    }
    
    response = client.post("/api/v1/meetings/upload", files=file_payload, data=data_payload)
    assert response.status_code == 400
    detail = response.json().get("detail", "")
    assert "intelligible" in detail.lower() or "empty" in detail.lower() or "text" in detail.lower()
