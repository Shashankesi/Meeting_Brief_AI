import pytest
from app.services.transcription import parse_transcript_text_to_segments
from app.services.preprocessing import preprocess_segments, clean_utterance_text
from app.services.extractor import extract_structured_information
from app.services.evidence_grounding import ground_claims_with_evidence, compute_token_overlap_score
from app.services.confidence_scorer import compute_evidence_confidence_score
from app.services.hallucination_checker import verify_extracted_claims
from app.services.evaluation_metrics import calculate_precision_recall_f1

SAMPLE_TRANSCRIPT = """[00:01:10] Speaker 1: We decided to migrate the database to PostgreSQL.
[00:01:40] Speaker 2: I can prepare the migration script by Friday.
[00:02:15] Speaker 1: What is the estimated downtime?
[00:02:30] Speaker 3: A potential risk is the webhook retry failure during switchover."""

def test_transcription_parser():
    segments, participants, duration = parse_transcript_text_to_segments(SAMPLE_TRANSCRIPT)
    assert len(segments) == 4
    assert len(participants) == 3
    assert segments[0]["speaker_id"] == "Speaker 1"
    assert segments[0]["timestamp_start"] == "00:01:10"
    assert "PostgreSQL" in segments[0]["original_text"]

def test_preprocessing_non_destructive():
    raw_text = "Um, like, we should basically, uh, migrate to PostgreSQL."
    cleaned = clean_utterance_text(raw_text)
    assert "Um" not in cleaned
    assert "PostgreSQL" in cleaned

def test_structured_extraction():
    segments, _, _ = parse_transcript_text_to_segments(SAMPLE_TRANSCRIPT)
    clean_segs = preprocess_segments(segments)
    extractions = extract_structured_information(clean_segs)
    
    assert len(extractions["decisions"]) >= 1
    assert len(extractions["action_items"]) >= 1
    assert extractions["action_items"][0]["owner"] == "Speaker 2"
    assert "Friday" in extractions["action_items"][0]["deadline"]

def test_evidence_grounding_and_confidence():
    segments, _, _ = parse_transcript_text_to_segments(SAMPLE_TRANSCRIPT)
    clean_segs = preprocess_segments(segments)
    extractions = extract_structured_information(clean_segs)
    
    grounded_actions = ground_claims_with_evidence(extractions["action_items"], clean_segs)
    assert len(grounded_actions[0]["evidence_segment_ids"]) > 0
    
    score, reason = compute_evidence_confidence_score(grounded_actions[0])
    assert score >= 0.80
    assert "Speaker 2" in reason or "Friday" in reason

def test_hallucination_verification():
    segments, _, _ = parse_transcript_text_to_segments(SAMPLE_TRANSCRIPT)
    clean_segs = preprocess_segments(segments)
    
    claims = [
        {"text": "I can prepare the migration script by Friday", "speaker": "Speaker 2"},
        {"text": "The project will launch on Mars next month", "speaker": "Unknown"} # Hallucinated claim
    ]
    
    verifs, metrics = verify_extracted_claims(claims, clean_segs)
    assert len(verifs) == 2
    assert verifs[0]["support_status"] in ["Supported", "Partially Supported"]
    assert verifs[1]["support_status"] == "Unsupported"
    assert metrics["unsupported_count"] == 1
    assert metrics["hallucination_rate_percent"] == 50.0

def test_evaluation_precision_recall_f1():
    preds = [
        {"task": "Prepare migration script", "owner": "Shashank", "deadline": "Friday"},
        {"task": "Random unassigned task", "owner": "Unknown", "deadline": "None"}
    ]
    gts = [
        {"target_text": "Prepare database migration script", "owner": "Shashank", "deadline": "Friday"}
    ]
    res = calculate_precision_recall_f1(preds, gts, "action_item")
    assert res["true_positives"] == 1
    assert res["precision"] == 0.5
    assert res["recall"] == 1.0
    assert round(res["f1"], 2) == 0.67
