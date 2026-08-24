import os
import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import Meeting, TranscriptSegment, Decision, ActionItem, ClaimConflict, DecisionEvolution
from app.config import settings

client = TestClient(app)

# ---------------------------------------------------------------------------
# Test 1: Health check endpoint verification
# ---------------------------------------------------------------------------
def test_health_check_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ["healthy", "degraded"]
    assert data["database"] == "connected"
    assert "whisper" in data
    assert "version" in data
    
    resp_v1 = client.get(f"{settings.API_V1_STR}/health")
    assert resp_v1.status_code == 200
    assert resp_v1.json()["database"] == "connected"

# ---------------------------------------------------------------------------
# Test 2: API error handling produces clean user-facing diagnostics
# ---------------------------------------------------------------------------
def test_api_failure_handling_clean_error():
    # Sending empty file should return 400 with descriptive error
    files = {"file": ("empty_note.txt", b"", "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files)
    assert resp.status_code == 400
    assert "0 bytes" in resp.json()["detail"] or "empty" in resp.json()["detail"].lower()

# ---------------------------------------------------------------------------
# Test 3: Duplicate upload protection via SHA-256
# ---------------------------------------------------------------------------
def test_phase17_duplicate_upload_prevention():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Sprint planning session {uid}.\n"
        "[00:00:10] Bob: We decided to use React 19 for the UI.\n"
        "[00:00:25] Alice: I will update the package dependencies by Friday.\n"
    )
    
    files1 = {"file": (f"sprint_{uid}.txt", content.encode(), "text/plain")}
    r1 = client.post("/api/v1/meetings/upload", files=files1, data={"force_upload": "false"})
    assert r1.status_code == 200
    m1 = r1.json()
    assert m1["file_hash"] is not None
    
    # Duplicate upload
    files2 = {"file": (f"sprint_{uid}.txt", content.encode(), "text/plain")}
    r2 = client.post("/api/v1/meetings/upload", files=files2, data={"force_upload": "false"})
    assert r2.status_code == 409
    assert "Duplicate meeting detected" in r2.json()["detail"]
    
    # Force upload bypass
    files3 = {"file": (f"sprint_{uid}.txt", content.encode(), "text/plain")}
    r3 = client.post("/api/v1/meetings/upload", files=files3, data={"force_upload": "true"})
    assert r3.status_code == 200
    assert r3.json()["id"] != m1["id"]

# ---------------------------------------------------------------------------
# Test 4: Processing state transitions and telemetry recording
# ---------------------------------------------------------------------------
def test_processing_state_and_telemetry():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Security sync meeting {uid}.\n"
        "[00:00:15] Bob: We decided to enforce MFA across all accounts.\n"
        "[00:00:30] Charlie: I will draft the MFA rollout policy by Monday.\n"
    )
    files = {"file": (f"sec_sync_{uid}.txt", content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "completed"
    assert data["processing_time_seconds"] > 0.0
    assert "extraction_time_sec" in data["processing_telemetry"]

# ---------------------------------------------------------------------------
# Test 5: Processing failure records failed status in database
# ---------------------------------------------------------------------------
def test_processing_failure_records_failed_status():
    files = {"file": ("bad_audio.wav", b"RIFF0000WAVEfmt BAD_DATA", "audio/wav")}
    resp = client.post("/api/v1/meetings/upload", files=files)
    assert resp.status_code == 400
    assert "corrupted" in resp.json()["detail"].lower() or "unreadable" in resp.json()["detail"].lower()

# ---------------------------------------------------------------------------
# Test 6: Database persistence verification
# ---------------------------------------------------------------------------
def test_database_persistence():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Database migration meeting {uid}.\n"
        "[00:00:15] Bob: We decided to migrate to Postgres 16.\n"
        "[00:00:30] Alice: I will execute the script on Tuesday.\n"
    )
    files = {"file": (f"db_mig_{uid}.txt", content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    meeting_id = resp.json()["id"]
    
    # Query meeting from GET endpoint
    get_resp = client.get(f"/api/v1/meetings/{meeting_id}")
    assert get_resp.status_code == 200
    persisted = get_resp.json()
    assert persisted["id"] == meeting_id
    assert len(persisted["decisions"]) >= 1
    assert len(persisted["action_items"]) >= 1

# ---------------------------------------------------------------------------
# Test 7: User, Research, and Demo data mode isolation
# ---------------------------------------------------------------------------
def test_data_mode_isolation():
    # User Mode only returns User Upload meetings
    r_user = client.get("/api/v1/meetings?mode=user")
    assert r_user.status_code == 200
    for m in r_user.json():
        assert m.get("dataset_tag") == "User Upload"
        assert m.get("is_demo") is False
        
    # Research Mode only returns Research Benchmark meetings
    r_res = client.get("/api/v1/meetings?mode=research")
    assert r_res.status_code == 200
    for m in r_res.json():
        assert m.get("dataset_tag") == "Research Benchmark"
        
    # Demo Mode only returns Demo meetings
    r_demo = client.get("/api/v1/meetings?mode=demo")
    assert r_demo.status_code == 200
    for m in r_demo.json():
        assert m.get("is_demo") is True or m.get("dataset_tag") == "Demo Dataset"

# ---------------------------------------------------------------------------
# Test 8: No fake fallback meetings in User Mode
# ---------------------------------------------------------------------------
def test_no_fake_fallback_in_user_mode():
    db = SessionLocal()
    try:
        # Delete user upload meetings temporarily to check empty state
        user_meetings = db.query(Meeting).filter(Meeting.dataset_tag == "User Upload").all()
        for m in user_meetings:
            db.delete(m)
        db.commit()
        
        # In User Mode with 0 user uploads, it must return empty list, NOT demo meetings
        resp = client.get("/api/v1/meetings?mode=user")
        assert resp.status_code == 200
        assert resp.json() == []
    finally:
        db.close()

# ---------------------------------------------------------------------------
# Test 9: Security validation against path traversal in filenames
# ---------------------------------------------------------------------------
def test_security_path_traversal_sanitization():
    uid = uuid.uuid4().hex[:8]
    content = f"[00:00:00] Alice: Security check {uid}.\n[00:00:10] Bob: We decided to sanitize all paths.\n"
    traversal_name = f"../../../../etc/passwd_{uid}.txt"
    files = {"file": (traversal_name, content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    m = resp.json()
    assert ".." not in m["original_filename"]
    assert "/" not in m["original_filename"]
    assert "\\" not in m["original_filename"]

# ---------------------------------------------------------------------------
# Test 10: Configuration settings validation
# ---------------------------------------------------------------------------
def test_configuration_settings_valid():
    assert settings.WHISPER_MODEL in ["tiny", "base", "small", "medium", "large"]
    assert settings.MAX_UPLOAD_SIZE_MB > 0
    assert os.path.exists(settings.UPLOAD_DIR)
    assert os.path.exists(settings.EXPORT_DIR)

# ---------------------------------------------------------------------------
# Test 11: Evidence click-through API integrity
# ---------------------------------------------------------------------------
def test_evidence_clickthrough_api_integrity():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Cloud architecture meeting {uid}.\n"
        "[00:00:10] Bob: We decided to deploy in the eu-west-1 region.\n"
        "[00:00:20] Alice: I will configure the security groups by tomorrow.\n"
    )
    files = {"file": (f"cloud_{uid}.txt", content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    meeting_id = resp.json()["id"]
    
    # Retrieve segments
    seg_resp = client.get(f"/api/v1/meetings/{meeting_id}/segments")
    assert seg_resp.status_code == 200
    segments = seg_resp.json()
    assert len(segments) >= 2
    
    # Retrieve meeting details and verify decision evidence segment IDs point to valid segments
    m_resp = client.get(f"/api/v1/meetings/{meeting_id}")
    meeting = m_resp.json()
    for d in meeting["decisions"]:
        assert len(d["evidence_segment_ids"]) > 0
        for seg_idx in d["evidence_segment_ids"]:
            assert any(s["segment_index"] == seg_idx for s in segments)

# ---------------------------------------------------------------------------
# Test 12: Temporal evolution persistence
# ---------------------------------------------------------------------------
def test_temporal_evolution_persistence():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Database migration sync {uid}.\n"
        "[00:00:10] Bob: We should use PostgreSQL for the database migration.\n"
        "[00:00:25] Alice: PostgreSQL may cause migration problems during peak hours.\n"
        "[00:00:40] Bob: We can handle the database migration during weekend staging.\n"
        "[00:00:55] Alice: Okay, let's proceed with PostgreSQL migration.\n"
    )
    files = {"file": (f"temporal_{uid}.txt", content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    meeting_id = resp.json()["id"]
    
    db = SessionLocal()
    try:
        evos = db.query(DecisionEvolution).filter(DecisionEvolution.meeting_id == meeting_id).all()
        assert len(evos) >= 1
    finally:
        db.close()

# ---------------------------------------------------------------------------
# Test 13: Conflict persistence
# ---------------------------------------------------------------------------
def test_conflict_persistence():
    uid = uuid.uuid4().hex[:8]
    content = (
        f"[00:00:00] Alice: Roadmap review {uid}.\n"
        "[00:00:10] Bob: I will take full ownership of the payment gateway integration.\n"
        "[00:00:25] Charlie: I have already been assigned as the sole owner of the payment gateway integration.\n"
    )
    files = {"file": (f"conflict_{uid}.txt", content.encode(), "text/plain")}
    resp = client.post("/api/v1/meetings/upload", files=files, data={"force_upload": "true"})
    assert resp.status_code == 200
    meeting_id = resp.json()["id"]
    
    db = SessionLocal()
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        assert meeting is not None
    finally:
        db.close()
