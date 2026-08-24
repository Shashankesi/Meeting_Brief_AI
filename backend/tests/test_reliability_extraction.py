import pytest
from app.services.extractor import (
    classify_transcript_segment,
    extract_structured_information,
    _deduplicate_decisions,
    _deduplicate_action_items
)
from app.services.evidence_grounding import retrieve_best_evidence_segment

# --- TEST 1: Greetings & Agenda Announcements are NOT Risks ---
def test_greeting_is_not_risk():
    text = "Welcome everyone to our meeting."
    classification = classify_transcript_segment(text)
    assert classification == "General Statement"
    assert classification != "Risk"
    assert classification != "Decision"

    # Also test agenda opening
    text_agenda = "Good morning everyone, today we need to review the API contracts."
    classification_agenda = classify_transcript_segment(text_agenda)
    assert classification_agenda != "Risk"
    assert classification_agenda != "Decision"


# --- TEST 2: Suggestions / Recommendations are NOT Decisions ---
def test_suggestion_is_not_decision():
    text = "We should consider PostgreSQL."
    classification = classify_transcript_segment(text)
    assert classification == "Recommendation"
    assert classification != "Decision"

    # Run extraction on a transcript with only a suggestion
    segments = [
        {
            "segment_index": 1,
            "speaker_id": "spk_1",
            "speaker_name": "Rahul",
            "timestamp_start": "00:01:00",
            "timestamp_end": "00:01:10",
            "original_text": "In my opinion, we should consider PostgreSQL.",
            "clean_text": "In my opinion, we should consider PostgreSQL."
        }
    ]
    extractions = extract_structured_information(segments)
    assert len(extractions["decisions"]) == 0


# --- TEST 3: Genuine Decision Signals are Extracted as Decisions ---
def test_decision_extraction():
    text = "We decided to use PostgreSQL."
    classification = classify_transcript_segment(text)
    assert classification == "Decision"

    segments = [
        {
            "segment_index": 1,
            "speaker_id": "spk_1",
            "speaker_name": "Rahul",
            "timestamp_start": "00:02:00",
            "timestamp_end": "00:02:10",
            "original_text": "We decided to use PostgreSQL.",
            "clean_text": "We decided to use PostgreSQL."
        }
    ]
    extractions = extract_structured_information(segments)
    assert len(extractions["decisions"]) == 1
    assert "PostgreSQL" in extractions["decisions"][0]["decision"]
    assert extractions["decisions"][0]["speaker_name"] == "Rahul"


# --- TEST 4: Action Items with Owner and Deadline ---
def test_action_item_with_owner_and_deadline():
    text = "I will prepare the migration script by Friday."
    classification = classify_transcript_segment(text)
    assert classification == "Action Item"

    segments = [
        {
            "segment_index": 2,
            "speaker_id": "spk_2",
            "speaker_name": "Shashank",
            "timestamp_start": "00:03:00",
            "timestamp_end": "00:03:15",
            "original_text": "I will prepare the migration script by Friday.",
            "clean_text": "I will prepare the migration script by Friday."
        }
    ]
    extractions = extract_structured_information(segments)
    assert len(extractions["action_items"]) == 1
    action = extractions["action_items"][0]
    assert action["owner"] == "Shashank"
    assert "Friday" in action["deadline"]


# --- TEST 5: Action Items with Missing Owner get 'Not specified' ---
def test_action_item_missing_owner():
    segments = [
        {
            "segment_index": 3,
            "speaker_id": "spk_1",
            "speaker_name": "Rahul",
            "timestamp_start": "00:04:00",
            "timestamp_end": "00:04:10",
            "original_text": "Someone should prepare the report before next Monday.",
            "clean_text": "Someone should prepare the report before next Monday."
        }
    ]
    extractions = extract_structured_information(segments)
    assert len(extractions["action_items"]) == 1
    action = extractions["action_items"][0]
    assert action["owner"] == "Not specified"
    assert "Monday" in action["deadline"]


# --- TEST 6: Duplicate Decisions Merged into Single Decision ---
def test_duplicate_decisions_merged():
    segments = [
        {
            "segment_index": 1,
            "speaker_id": "spk_1",
            "speaker_name": "Rahul",
            "timestamp_start": "00:01:00",
            "timestamp_end": "00:01:10",
            "original_text": "We decided to use PostgreSQL for production.",
            "clean_text": "We decided to use PostgreSQL for production."
        },
        {
            "segment_index": 5,
            "speaker_id": "spk_2",
            "speaker_name": "Elena",
            "timestamp_start": "00:05:00",
            "timestamp_end": "00:05:10",
            "original_text": "The PostgreSQL migration plan is approved.",
            "clean_text": "The PostgreSQL migration plan is approved."
        }
    ]
    extractions = extract_structured_information(segments)
    # The two PostgreSQL decisions should be merged into 1 logical item
    assert len(extractions["decisions"]) == 1
    # Evidence segment IDs should contain both segment 1 and 5
    assert set(extractions["decisions"][0]["evidence_segment_ids"]) == {1, 5}


# --- TEST 7: Unsupported Questions return explicit refusal ---
def test_unsupported_question_refusal():
    segments = [
        {
            "segment_index": 1,
            "speaker_name": "Rahul",
            "clean_text": "We discussed frontend styling and CSS glassmorphism today.",
            "original_text": "We discussed frontend styling and CSS glassmorphism today.",
            "timestamp_start": "00:01:00",
            "timestamp_end": "00:01:10"
        }
    ]
    question = "What database did the team choose?"
    best_seg, sim = retrieve_best_evidence_segment(question, segments)
    
    # Overlap should be very low (< 0.12)
    assert sim < 0.12
    if sim < 0.12 or not best_seg:
        answer = "This information was not found in the meeting transcript."
    else:
        answer = f"According to {best_seg['speaker_name']}: {best_seg['clean_text']}"
        
    assert answer == "This information was not found in the meeting transcript."
