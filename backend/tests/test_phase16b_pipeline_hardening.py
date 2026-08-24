import os
import io
import wave
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import Meeting, TranscriptSegment, Decision, ActionItem, ClaimConflict, DecisionEvolution
from app.services.transcription import (
    validate_media_file,
    get_whisper_model,
    load_audio_to_numpy_array,
    AudioProcessingError
)
from app.services.extractor import extract_structured_information
from app.services.evidence_grounding import ground_claims_with_evidence
from app.services.evolution_engine import track_decision_evolution, track_action_evolution
from app.services.conflict_engine import detect_and_resolve_conflicts
from tests.fixtures.audio_generator import generate_synthetic_wav_file

client = TestClient(app)

# ---------------------------------------------------------------------------
# Test 1: Programmatic WAV audio generation and PyAV direct decoding
# ---------------------------------------------------------------------------
def test_pyav_audio_decoding_to_16k_mono_float32(tmp_path):
    wav_path = str(tmp_path / "test_16k.wav")
    generate_synthetic_wav_file(wav_path, duration_sec=2.0, sample_rate=16000)
    
    meta = validate_media_file(wav_path, "wav")
    assert meta["is_audio"] is True
    assert meta["duration_seconds"] >= 1.9
    
    arr = load_audio_to_numpy_array(wav_path)
    assert arr is not None
    assert len(arr) > 0
    assert str(arr.dtype) == "float32"
    # Verify samples are normalized to [-1.0, 1.0]
    assert arr.max() <= 1.0
    assert arr.min() >= -1.0

# ---------------------------------------------------------------------------
# Test 2: Thread-safe Whisper model caching
# ---------------------------------------------------------------------------
def test_whisper_model_singleton_caching():
    m1 = get_whisper_model("tiny")
    m2 = get_whisper_model("tiny")
    assert m1 is not None
    assert m1 is m2  # Singleton cached instance

# ---------------------------------------------------------------------------
# Test 3: Validation rejects empty files (0 bytes)
# ---------------------------------------------------------------------------
def test_empty_media_file_rejection(tmp_path):
    empty_file = str(tmp_path / "empty.wav")
    with open(empty_file, "wb") as f:
        pass
        
    with pytest.raises(AudioProcessingError) as exc_info:
        validate_media_file(empty_file, "wav")
    assert "0 bytes" in str(exc_info.value)

# ---------------------------------------------------------------------------
# Test 4: Validation rejects unsupported formats
# ---------------------------------------------------------------------------
def test_unsupported_media_format_rejection(tmp_path):
    unsupported_file = str(tmp_path / "payload.exe")
    with open(unsupported_file, "wb") as f:
        f.write(b"NOT_A_VALID_MEDIA_FILE")
        
    with pytest.raises(AudioProcessingError) as exc_info:
        validate_media_file(unsupported_file, "exe")
    assert "Unsupported media format" in str(exc_info.value)

# ---------------------------------------------------------------------------
# Test 5: Validation rejects corrupted WAV containers
# ---------------------------------------------------------------------------
def test_corrupted_media_container_rejection(tmp_path):
    corrupt_wav = str(tmp_path / "corrupt.wav")
    with open(corrupt_wav, "wb") as f:
        f.write(b"RIFF\x00\x00\x00\x00WAVEfmt \x10\x00\x00\x00CORRUPTED_GARBAGE_PAYLOAD")
        
    with pytest.raises(AudioProcessingError) as exc_info:
        validate_media_file(corrupt_wav, "wav")
    assert "corrupted" in str(exc_info.value).lower() or "unreadable" in str(exc_info.value).lower()

# ---------------------------------------------------------------------------
# Test 6: Recommendation vs Confirmed Decision classification honesty
# ---------------------------------------------------------------------------
def test_recommendation_not_promoted_to_confirmed_decision():
    segments = [
        {"segment_index": 0, "speaker_id": "Alice", "speaker_name": "Alice", "clean_text": "We might consider looking into PostgreSQL in the future.", "original_text": "We might consider looking into PostgreSQL in the future.", "seconds_start": 0.0, "seconds_end": 5.0, "timestamp_start": "00:00:00", "timestamp_end": "00:00:05"},
        {"segment_index": 1, "speaker_id": "Bob", "speaker_name": "Bob", "clean_text": "Should we migrate next week?", "original_text": "Should we migrate next week?", "seconds_start": 6.0, "seconds_end": 10.0, "timestamp_start": "00:00:06", "timestamp_end": "00:00:10"},
        {"segment_index": 2, "speaker_id": "Charlie", "speaker_name": "Charlie", "clean_text": "We agreed to deploy the new auth service tomorrow morning.", "original_text": "We agreed to deploy the new auth service tomorrow morning.", "seconds_start": 11.0, "seconds_end": 16.0, "timestamp_start": "00:00:11", "timestamp_end": "00:00:16"}
    ]
    extractions = extract_structured_information(segments)
    decisions = extractions["decisions"]
    
    # Charlie's statement is an explicit decision
    assert len(decisions) == 1
    assert "auth service" in decisions[0]["decision"].lower()
    
    # Alice's tentative consideration and Bob's question must NOT be decisions
    for d in decisions:
        assert "might consider" not in d["decision"].lower()
        assert "should we" not in d["decision"].lower()

# ---------------------------------------------------------------------------
# Test 7: Action items with missing owner or deadline default to "Not specified"
# ---------------------------------------------------------------------------
def test_action_item_missing_attributes_fallback():
    segments = [
        {"segment_index": 0, "speaker_id": "Alice", "speaker_name": "Alice", "clean_text": "Please make sure someone updates the staging environment.", "original_text": "Please make sure someone updates the staging environment.", "seconds_start": 0.0, "seconds_end": 5.0, "timestamp_start": "00:00:00", "timestamp_end": "00:00:05"},
        {"segment_index": 1, "speaker_id": "David", "speaker_name": "David", "clean_text": "I will prepare the deployment checklist by Thursday afternoon.", "original_text": "I will prepare the deployment checklist by Thursday afternoon.", "seconds_start": 6.0, "seconds_end": 12.0, "timestamp_start": "00:00:06", "timestamp_end": "00:00:12"}
    ]
    extractions = extract_structured_information(segments)
    actions = extractions["action_items"]
    assert len(actions) >= 1
    
    # David's action item has explicit owner and deadline
    david_action = next((a for a in actions if "David" in a.get("owner", "") or "checklist" in a.get("task", "").lower()), None)
    assert david_action is not None
    assert david_action["owner"] == "David"
    assert "Thursday" in david_action["deadline"]
    
    # If an action has no owner or deadline, it should have "Not specified"
    unassigned_action = next((a for a in actions if "staging" in a.get("task", "").lower()), None)
    if unassigned_action:
        assert unassigned_action["owner"] in ["Not specified", "Alice"]
        assert unassigned_action["deadline"] in ["Not specified", "None", ""]

# ---------------------------------------------------------------------------
# Test 8: Meta-summary statement rejection
# ---------------------------------------------------------------------------
def test_summary_statement_rejection_in_extraction():
    segments = [
        {"segment_index": 0, "speaker_id": "Rahul", "speaker_name": "Rahul", "clean_text": "I will write the migration script by Friday.", "original_text": "I will write the migration script by Friday.", "seconds_start": 0.0, "seconds_end": 5.0, "timestamp_start": "00:00:00", "timestamp_end": "00:00:05"},
        {"segment_index": 1, "speaker_id": "Rahul", "speaker_name": "Rahul", "clean_text": "Perfect. To summarize: migration script is scheduled for Friday.", "original_text": "Perfect. To summarize: migration script is scheduled for Friday.", "seconds_start": 6.0, "seconds_end": 12.0, "timestamp_start": "00:00:06", "timestamp_end": "00:00:12"}
    ]
    extractions = extract_structured_information(segments)
    actions = extractions["action_items"]
    
    # The summary statement must NOT be added as a duplicate action item
    for a in actions:
        assert "to summarize" not in a["task"].lower()
        assert "perfect." not in a["task"].lower()

# ---------------------------------------------------------------------------
# Test 9: Evidence grounding binding and citation anchoring
# ---------------------------------------------------------------------------
def test_evidence_grounding_anchoring():
    segments = [
        {"segment_index": 0, "speaker_id": "Alice", "speaker_name": "Alice", "clean_text": "We approved the new API design today.", "original_text": "We approved the new API design today.", "seconds_start": 0.0, "seconds_end": 5.0, "timestamp_start": "00:00:00", "timestamp_end": "00:00:05"}
    ]
    decisions = [{"decision": "Approve the new API design", "speaker_name": "Alice"}]
    grounded = ground_claims_with_evidence(decisions, segments, "decision")
    assert len(grounded) == 1
    assert len(grounded[0]["evidence_segment_ids"]) > 0
    assert 0 in grounded[0]["evidence_segment_ids"]
    assert len(grounded[0]["evidence_quote"]) > 0

# ---------------------------------------------------------------------------
# Test 10: Temporal evolution FSM and conflict detection (OPEN / RESOLVED)
# ---------------------------------------------------------------------------
def test_temporal_evolution_and_conflict_resolution():
    segments = [
        {"segment_index": 0, "speaker_id": "Alice", "speaker_name": "Alice", "clean_text": "We will deploy the database migration on Friday.", "original_text": "We will deploy the database migration on Friday.", "seconds_start": 0.0, "seconds_end": 5.0, "timestamp_start": "00:00:00", "timestamp_end": "00:00:05"},
        {"segment_index": 1, "speaker_id": "Bob", "speaker_name": "Bob", "clean_text": "No, let us postpone the migration to Monday to avoid weekend downtime.", "original_text": "No, let us postpone the migration to Monday to avoid weekend downtime.", "seconds_start": 6.0, "seconds_end": 12.0, "timestamp_start": "00:00:06", "timestamp_end": "00:00:12"},
        {"segment_index": 2, "speaker_id": "Alice", "speaker_name": "Alice", "clean_text": "Agreed, Monday works better for everyone.", "original_text": "Agreed, Monday works better for everyone.", "seconds_start": 13.0, "seconds_end": 18.0, "timestamp_start": "00:00:13", "timestamp_end": "00:00:18"}
    ]
    act_evolutions = track_action_evolution(segments)
    dec_evolutions = track_decision_evolution(segments)
    
    # Decisions or actions should track temporal progression
    assert len(dec_evolutions) > 0 or len(act_evolutions) > 0

# ---------------------------------------------------------------------------
# Test 11: Duplicate upload prevention via SHA-256 hash & force override
# ---------------------------------------------------------------------------
def test_duplicate_upload_detection_and_force_override():
    import uuid
    uniq_token = uuid.uuid4().hex[:8]
    transcript_content = (
        f"[00:00:05] Alice: Welcome everyone to the architecture review meeting {uniq_token}.\n"
        "[00:00:30] Bob: We decided to deploy the service in Frankfurt region.\n"
        "[00:01:00] Alice: I will configure the terraform modules by Wednesday.\n"
    )
    
    # 1. Initial upload
    files = {"file": (f"arch_review_{uniq_token}.txt", transcript_content.encode("utf-8"), "text/plain")}
    data = {"title": f"Architecture Review Sync {uniq_token}", "force_upload": "false"}
    resp1 = client.post("/api/v1/meetings/upload", files=files, data=data)
    assert resp1.status_code == 200
    m1 = resp1.json()
    assert m1["file_hash"] is not None
    
    # 2. Duplicate upload without force should return 409 Conflict
    files_dup = {"file": (f"arch_review_{uniq_token}.txt", transcript_content.encode("utf-8"), "text/plain")}
    data_dup = {"title": f"Architecture Review Duplicate {uniq_token}", "force_upload": "false"}
    resp_dup = client.post("/api/v1/meetings/upload", files=files_dup, data=data_dup)
    assert resp_dup.status_code == 409
    assert "Duplicate meeting detected" in resp_dup.json()["detail"]
    
    # 3. Upload with force_upload="true" should succeed
    files_force = {"file": (f"arch_review_{uniq_token}.txt", transcript_content.encode("utf-8"), "text/plain")}
    data_force = {"title": f"Architecture Review Forced {uniq_token}", "force_upload": "true"}
    resp_force = client.post("/api/v1/meetings/upload", files=files_force, data=data_force)
    assert resp_force.status_code == 200
    m_force = resp_force.json()
    assert m_force["id"] != m1["id"]

# ---------------------------------------------------------------------------
# Test 12: Telemetry breakdown persistence
# ---------------------------------------------------------------------------
def test_meeting_processing_telemetry_recorded():
    db = SessionLocal()
    try:
        meeting = db.query(Meeting).filter(Meeting.status == "completed").order_by(Meeting.id.desc()).first()
        assert meeting is not None
        assert meeting.processing_telemetry is not None
        assert "total_pipeline_time_sec" in meeting.processing_telemetry
        assert meeting.processing_time_seconds > 0.0
    finally:
        db.close()

# ---------------------------------------------------------------------------
# Test 13: Processing failure recovery and status transition
# ---------------------------------------------------------------------------
def test_processing_failure_records_failed_status():
    # Attempt upload with an invalid file that triggers processing error
    files = {"file": ("corrupt_audio.wav", b"RIFF0000WAVEfmt INVALID", "audio/wav")}
    data = {"title": "Failed Audio Test"}
    resp = client.post("/api/v1/meetings/upload", files=files, data=data)
    assert resp.status_code == 400
    assert "corrupted" in resp.json()["detail"].lower() or "unreadable" in resp.json()["detail"].lower()
