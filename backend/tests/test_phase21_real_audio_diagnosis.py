import pytest
import os
import re
import numpy as np
from unittest.mock import MagicMock, patch

from app.services.preprocessing import sanitize_meeting_title, preprocess_segments, clean_utterance_text
from app.services.transcription import (
    parse_transcript_text_to_segments,
    load_audio_to_numpy_array,
    validate_media_file,
    AudioProcessingError
)
from app.services.extractor import (
    classify_transcript_segment,
    _extract_decisions_from_segments,
    _extract_action_items_from_segments,
    _extract_topics_from_segments
)
from app.services.evolution_engine import track_decision_evolution, track_action_evolution
from app.services.brief_generator import generate_evidence_grounded_brief
from app.services.hallucination_checker import verify_extracted_claims


# ---------------------------------------------------------------------------
# Test 1: Title Sanitization (YouTube, Bitrate, Quality Tags & Channel Suffixes)
# ---------------------------------------------------------------------------

def test_title_sanitization_removes_bitrate_and_channel_metadata():
    raw_name = "Business English Conversation Practice Listening & Speaking Skills Supply Chain Optimization - Business English Channel (128k).mp3"
    clean = sanitize_meeting_title(filename=raw_name)
    assert "(128k)" not in clean
    assert "128k" not in clean
    assert "Business English Channel" not in clean
    assert "Supply Chain Optimization" in clean
    assert clean.startswith("Business English Conversation Practice")

    # User-provided custom title preservation
    custom_title = "Quarterly Supply Chain Optimization Sync"
    clean_custom = sanitize_meeting_title(raw_title=custom_title, filename=raw_name)
    assert clean_custom == "Quarterly Supply Chain Optimization Sync"


# ---------------------------------------------------------------------------
# Test 2: Real Audio Dialogue Transcript Parsing & Attribution Fallback
# ---------------------------------------------------------------------------

def test_real_audio_transcript_parsing_and_speaker_attribution():
    dialogue_transcript = (
        "[00:00:00 - 00:00:07] Speaker 1: Good morning, John.\n"
        "[00:00:07 - 00:00:12] Speaker 1: Thanks for joining today's discussion on optimizing our supply chain for better efficiency.\n"
        "[00:00:12 - 00:00:13] Speaker 1: Good morning Lucy.\n"
        "[00:00:13 - 00:00:19] Speaker 1: This is a crucial topic and I'm looking forward to discussing ways to improve our processes."
    )
    segments, participants, total_dur = parse_transcript_text_to_segments(dialogue_transcript)
    assert len(segments) == 4
    assert len(participants) == 1
    assert participants[0]["speaker_id"] == "Speaker 1"
    assert participants[0]["utterance_count"] == 4
    assert total_dur >= 19.0


# ---------------------------------------------------------------------------
# Test 3: Recommendation / Discussion vs Action Item Grounding
# ---------------------------------------------------------------------------

def test_recommendation_and_discussion_not_extracted_as_action_items():
    educational_segments = [
        {"segment_index": 1, "speaker_name": "Speaker 1", "original_text": "We should consider working with multiple suppliers to reduce dependency on a single source.", "clean_text": "We should consider working with multiple suppliers to reduce dependency on a single source.", "timestamp_start": "00:00:48", "timestamp_end": "00:00:53"},
        {"segment_index": 2, "speaker_name": "Speaker 1", "original_text": "Regular supplier evaluations would help us measure their reliability and responsiveness.", "clean_text": "Regular supplier evaluations would help us measure their reliability and responsiveness.", "timestamp_start": "00:04:22", "timestamp_end": "00:04:28"},
        {"segment_index": 3, "speaker_name": "Speaker 1", "original_text": "Regular progress reports and supplier transparency updates should be shared with customers.", "clean_text": "Regular progress reports and supplier transparency updates should be shared with customers.", "timestamp_start": "00:09:31", "timestamp_end": "00:09:38"}
    ]
    
    # 1. Extractor should NOT classify recommendations as action items
    actions = _extract_action_items_from_segments(educational_segments)
    assert len(actions) == 0, "Recommendations such as 'We should consider...' must not be extracted as action items"
    
    # 2. Evolution engine should NOT hallucinate 'Prepare sprint review report' from the word 'reports'
    act_evolutions = track_action_evolution(educational_segments)
    assert len(act_evolutions) == 0, "No action evolutions should be created without true commitments"


# ---------------------------------------------------------------------------
# Test 4: Genuine Action Commitments are Preserved
# ---------------------------------------------------------------------------

def test_genuine_action_commitments_extracted_with_grounding():
    commitment_segments = [
        {"segment_index": 1, "speaker_name": "John", "original_text": "I will prepare the supplier evaluation scorecards by Friday.", "clean_text": "I will prepare the supplier evaluation scorecards by Friday.", "timestamp_start": "00:05:00", "timestamp_end": "00:05:15"}
    ]
    actions = _extract_action_items_from_segments(commitment_segments)
    assert len(actions) == 1
    assert actions[0]["owner"] == "John"
    assert "Friday" in actions[0]["deadline"]
    assert "scorecards" in actions[0]["task"]


# ---------------------------------------------------------------------------
# Test 5: Questions & Inquiries are Not Extracted as Decisions
# ---------------------------------------------------------------------------

def test_questions_and_inquiries_not_extracted_as_decisions():
    question_segments = [
        {"segment_index": 1, "speaker_name": "Speaker 1", "original_text": "What do you see as our biggest challenge?", "clean_text": "What do you see as our biggest challenge?", "timestamp_start": "00:00:24", "timestamp_end": "00:00:26"},
        {"segment_index": 2, "speaker_name": "Speaker 1", "original_text": "Have we identified the root causes of these delays?", "clean_text": "Have we identified the root causes of these delays?", "timestamp_start": "00:00:38", "timestamp_end": "00:00:41"},
        {"segment_index": 3, "speaker_name": "Speaker 1", "original_text": "Which system should we prioritize for better supply chain visibility?", "clean_text": "Which system should we prioritize for better supply chain visibility?", "timestamp_start": "00:05:38", "timestamp_end": "00:05:42"}
    ]
    decisions = _extract_decisions_from_segments(question_segments)
    assert len(decisions) == 0, "Inquiries and questions must never be classified as decisions"


# ---------------------------------------------------------------------------
# Test 6: Dynamic Topic Extraction Does Not Force Synthetic Sprint Labels
# ---------------------------------------------------------------------------

def test_dynamic_topic_extraction_on_supply_chain_text():
    supply_chain_segs = [
        {"segment_index": 1, "clean_text": "We need to optimize our supply chain logistics, reduce raw material delivery delays, and streamline warehouse fulfillment.", "timestamp_start": "00:00:00", "timestamp_end": "00:03:00"},
        {"segment_index": 2, "clean_text": "Supplier evaluations, performance scorecards, and multi-source vendor contracts mitigate disruption risks.", "timestamp_start": "00:03:00", "timestamp_end": "00:06:00"},
        {"segment_index": 3, "clean_text": "Eco-friendly packaging and route optimization help improve environmental sustainability.", "timestamp_start": "00:06:00", "timestamp_end": "00:09:00"}
    ]
    topics = _extract_topics_from_segments(supply_chain_segs)
    assert len(topics) >= 2
    topic_titles = [t["title"] for t in topics]
    assert any("Supply Chain" in t for t in topic_titles)
    assert any("Supplier" in t for t in topic_titles)


# ---------------------------------------------------------------------------
# Test 7: Executive Summary Formatting & Empty Section Removal
# ---------------------------------------------------------------------------

def test_brief_generator_produces_clean_markdown_without_leading_whitespace():
    meta = {"title": "Supply Chain Optimization Review"}
    topics = [{"title": "Supply Chain Logistics & Operations"}, {"title": "Supplier Management & Performance"}]
    
    exec_summary, agenda = generate_evidence_grounded_brief(
        meeting_meta=meta,
        topics=topics,
        decisions=[],
        action_items=[],
        questions=[],
        risks=[],
        unresolved=[],
        follow_ups=[],
        action_evolutions=[],
        decision_evolutions=[],
        conflicts=[]
    )
    
    assert exec_summary.startswith("### Meeting Objective")
    assert "### Decisions\n- *No formal decisions recorded in this session.*" in exec_summary
    assert "### Action Items\n- *No action items assigned during this session.*" in exec_summary
    # Ensure no duplicated topic titles in objective
    assert "Supply Chain Logistics & Operations, Supply Chain Logistics & Operations" not in exec_summary


# ---------------------------------------------------------------------------
# Test 8: Zero-Claim Verification Metric Integrity
# ---------------------------------------------------------------------------

def test_zero_claim_verification_produces_accurate_metrics():
    clean_segs = [{"segment_index": 1, "clean_text": "Hello team, welcome to the discussion.", "original_text": "Hello team, welcome to the discussion."}]
    verifs, metrics = verify_extracted_claims([], clean_segs)
    
    assert len(verifs) == 0
    assert metrics["total_claims"] == 0
    assert metrics["supported_count"] == 0
    assert metrics["unsupported_count"] == 0
    assert metrics["unsupported_claim_rate_percent"] == 0.0
    assert metrics["evidence_coverage_percent"] == 0.0
