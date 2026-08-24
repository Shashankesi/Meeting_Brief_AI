import pytest
from app.services.commitment_validator import (
    validate_action_item,
    validate_decision,
    validate_owner,
    validate_deadline,
    validate_all_extractions,
    STATUS_VERIFIED_ACTION,
    STATUS_LIKELY_ACTION,
    STATUS_NEEDS_REVIEW,
    STATUS_REJECTED_CONVERSATIONAL,
    STATUS_REJECTED_META_COMMENTARY,
    STATUS_REJECTED_HYPOTHETICAL,
    STATUS_REJECTED_QUESTION,
    STATUS_REJECTED_SUGGESTION,
    STATUS_VERIFIED_DECISION,
    STATUS_REJECTED_DISCUSSION,
    STATUS_REJECTED_DECISION_QUESTION,
    STATUS_REJECTED_DECISION_SUGGESTION
)
from app.services.executive_summarizer import generate_structured_executive_summary


# Test 1: Explicit Action Item -> VERIFIED_ACTION
def test_explicit_action_item_verified():
    candidate = {
        "task": "I'll send the document today.",
        "speaker_name": "Rahul",
        "evidence_segment_ids": [1]
    }
    result = validate_action_item(candidate)
    assert result["validation_status"] == STATUS_VERIFIED_ACTION
    assert result["is_accepted"] is True
    assert result["owner"] == "Rahul"
    assert result["deadline"] == "today"


# Test 2: Social/Conversational statement -> REJECTED_CONVERSATIONAL
def test_social_statement_rejected():
    candidate = {
        "task": "So, I will be hoping to celebrate him later with the team.",
        "speaker_name": "Sarah",
        "evidence_segment_ids": [2]
    }
    result = validate_action_item(candidate)
    assert result["validation_status"] == STATUS_REJECTED_CONVERSATIONAL
    assert result["is_accepted"] is False
    assert "social/personal" in result["validation_reason"]


# Test 3: Meta-commentary & Narration -> REJECTED_META_COMMENTARY
def test_meta_commentary_rejected():
    candidate_1 = {
        "task": "I was going to mention I'll type this in here.",
        "speaker_name": "Alex",
        "evidence_segment_ids": [3]
    }
    result_1 = validate_action_item(candidate_1)
    assert result_1["validation_status"] == STATUS_REJECTED_META_COMMENTARY
    assert result_1["is_accepted"] is False

    candidate_2 = {
        "task": "And we're at time. So, I will move on.",
        "speaker_name": "Alex",
        "evidence_segment_ids": [4]
    }
    result_2 = validate_action_item(candidate_2)
    assert result_2["validation_status"] == STATUS_REJECTED_META_COMMENTARY
    assert result_2["is_accepted"] is False


# Test 4: Suggestion without commitment -> NOT VERIFIED_ACTION
def test_suggestion_not_verified_action():
    candidate = {
        "task": "We should consider migrating to PostgreSQL when possible.",
        "speaker_name": "Dev",
        "evidence_segment_ids": [5]
    }
    result = validate_action_item(candidate)
    assert result["validation_status"] in (STATUS_REJECTED_SUGGESTION, STATUS_NEEDS_REVIEW)
    assert result["validation_status"] != STATUS_VERIFIED_ACTION
    assert result["is_accepted"] is False


# Test 5: Question phrased action -> REJECTED_QUESTION
def test_question_phrased_action_rejected():
    candidate = {
        "task": "Should we migrate the database by Friday?",
        "speaker_name": "Manager",
        "evidence_segment_ids": [6]
    }
    result = validate_action_item(candidate)
    assert result["validation_status"] == STATUS_REJECTED_QUESTION
    assert result["is_accepted"] is False


# Test 6: Maybe/suggestion with date -> NEEDS_REVIEW or REJECTED_SUGGESTION
def test_maybe_suggestion_needs_review():
    candidate = {
        "task": "Maybe we should move the staging release to Friday.",
        "speaker_name": "Lead",
        "evidence_segment_ids": [7]
    }
    result = validate_action_item(candidate)
    assert result["validation_status"] in (STATUS_NEEDS_REVIEW, STATUS_REJECTED_SUGGESTION)
    assert result["is_accepted"] is False


# Test 7: Explicit Agreement -> VERIFIED_DECISION
def test_agreed_decision_verified():
    candidate = {
        "decision": "We agreed to move the release to Friday.",
        "speaker_name": "Team Lead",
        "evidence_segment_ids": [8]
    }
    result = validate_decision(candidate)
    assert result["validation_status"] == STATUS_VERIFIED_DECISION
    assert result["is_accepted"] is True
    assert result["validation_score"] >= 0.90


# Test 8: Individual Opinion/Discussion -> NOT VERIFIED_DECISION
def test_individual_opinion_rejected_decision():
    candidate = {
        "decision": "I think PostgreSQL is better than MySQL.",
        "speaker_name": "Architect",
        "evidence_segment_ids": [9]
    }
    result = validate_decision(candidate)
    assert result["validation_status"] == STATUS_REJECTED_DISCUSSION
    assert result["is_accepted"] is False
    assert "opinion" in result["validation_reason"].lower() or "preference" in result["validation_reason"].lower()


# Test 9: Missing Owner -> "Not specified"
def test_missing_owner_fallback():
    owner = validate_owner("Someone should check the deployment logs.", None)
    assert owner == "Not specified"


# Test 10: Missing Deadline -> "Not specified"
def test_missing_deadline_fallback():
    deadline = validate_deadline("I'll prepare the performance benchmark.")
    assert deadline == "Not specified"

    deadline_with_date = validate_deadline("I'll prepare the performance benchmark by Friday.")
    assert deadline_with_date == "by Friday"


# Test 11: Structured Summary contains only grounded facts
def test_summary_grounded_facts():
    meta = {"title": "Sprint Planning", "duration_seconds": 1200}
    topics = [{"title": "API Refactoring", "description": "Discussed v2 routes"}]
    verified_decisions = [{"decision": "Adopt OpenAPI 3.1 specification.", "speaker_name": "Lead", "timestamp_start": "00:05:00", "evidence_segment_ids": [10]}]
    verified_actions = [{"task": "Draft OpenAPI schema.", "owner": "Alex", "deadline": "by Friday", "priority": "High", "evidence_segment_ids": [11]}]
    
    struct_sum, clean_md, agenda = generate_structured_executive_summary(
        meeting_meta=meta,
        topics=topics,
        verified_decisions=verified_decisions,
        verified_actions=verified_actions,
        questions=[],
        risks=[],
        unresolved=[],
        follow_ups=[]
    )
    
    assert struct_sum["summary_grounding_status"] == "GROUNDED"
    assert struct_sum["meeting_at_glance"]["verified_decisions_count"] == 1
    assert struct_sum["meeting_at_glance"]["verified_actions_count"] == 1
    assert "Adopt OpenAPI 3.1 specification." in clean_md
    assert "Draft OpenAPI schema." in clean_md


# Test 12: AI recommendation is never classified as a meeting decision
def test_ai_recommendation_distinct_from_decision():
    meta = {"title": "Technical Sync", "duration_seconds": 600}
    struct_sum, clean_md, agenda = generate_structured_executive_summary(
        meeting_meta=meta,
        topics=[],
        verified_decisions=[],
        verified_actions=[],
        questions=[],
        risks=[],
        unresolved=[{"issue": "Redis cluster memory limits"}],
        follow_ups=[]
    )
    
    assert len(struct_sum["decisions"]) == 0
    assert len(struct_sum["follow_up_agenda"]) > 0
    assert struct_sum["follow_up_agenda"][0]["type"] == "AI_RECOMMENDATION"
    assert "NOT A RECORDED MEETING DECISION" in struct_sum["follow_up_agenda"][0]["disclaimer"]
    assert "AI-GENERATED RECOMMENDATION" in agenda


# Test 13: Markdown output does not generate empty '#' cards
def test_no_empty_markdown_headings():
    meta = {"title": "Empty Sync", "duration_seconds": 300}
    struct_sum, clean_md, agenda = generate_structured_executive_summary(
        meeting_meta=meta,
        topics=[],
        verified_decisions=[],
        verified_actions=[],
        questions=[],
        risks=[],
        unresolved=[],
        follow_ups=[]
    )
    
    lines = clean_md.split("\n")
    for line in lines:
        stripped = line.strip()
        assert stripped not in ("#", "##", "###", "####"), f"Found empty header line: '{line}'"


# Test 14: Rejection of conversational chatter in bulk extractions
def test_validate_all_extractions_filtering():
    extractions = {
        "action_items": [
            {"task": "I'll send the updated PDF tomorrow.", "owner": "Karan", "evidence_segment_ids": [1]},
            {"task": "I'll put a note in there for that.", "owner": "Karan", "evidence_segment_ids": [2]},
            {"task": "I will be hoping to celebrate him later.", "owner": "Karan", "evidence_segment_ids": [3]},
            {"task": "We should consider updating docs.", "owner": "Karan", "evidence_segment_ids": [4]}
        ],
        "decisions": [
            {"decision": "We decided to deploy to production on Friday.", "speaker_name": "Dev", "evidence_segment_ids": [5]},
            {"decision": "I think MongoDB might be faster.", "speaker_name": "Dev", "evidence_segment_ids": [6]}
        ]
    }
    segments = [
        {"segment_index": 1, "clean_text": "I'll send the updated PDF tomorrow.", "speaker_name": "Karan"},
        {"segment_index": 2, "clean_text": "I'll put a note in there for that.", "speaker_name": "Karan"},
        {"segment_index": 3, "clean_text": "I will be hoping to celebrate him later.", "speaker_name": "Karan"},
        {"segment_index": 4, "clean_text": "We should consider updating docs.", "speaker_name": "Karan"},
        {"segment_index": 5, "clean_text": "We decided to deploy to production on Friday.", "speaker_name": "Dev"},
        {"segment_index": 6, "clean_text": "I think MongoDB might be faster.", "speaker_name": "Dev"}
    ]
    
    results = validate_all_extractions(extractions, segments)
    
    # Only genuine commitments pass
    assert len(results["verified_actions"]) == 1
    assert results["verified_actions"][0]["task"] == "I'll send the updated PDF tomorrow."
    
    # 2 rejected (meta-commentary + social), 1 rejected suggestion/needs review
    assert len(results["rejected_actions"]) >= 2
    
    # Only verified decision passes
    assert len(results["verified_decisions"]) == 1
    assert "We decided to deploy to production" in results["verified_decisions"][0]["decision"]
    assert len(results["rejected_decisions"]) == 1
    assert "MongoDB" in results["rejected_decisions"][0]["decision"]
    
    # Telemetry is populated
    assert results["telemetry"]["candidate_actions_count"] == 4
    assert results["telemetry"]["verified_actions_count"] == 1
    assert results["telemetry"]["candidate_decisions_count"] == 2
    assert results["telemetry"]["verified_decisions_count"] == 1


# Test 15: Context window validation
def test_context_window_evaluation():
    segments = [
        {"segment_index": 10, "clean_text": "Let's talk about the release checklist."},
        {"segment_index": 11, "clean_text": "I will prepare the deployment checklist by Thursday."},
        {"segment_index": 12, "clean_text": "Sounds good, agreed."}
    ]
    candidate = {
        "task": "I will prepare the deployment checklist by Thursday.",
        "speaker_name": "Karan",
        "evidence_segment_ids": [11]
    }
    res = validate_action_item(candidate, segments)
    assert res["validation_status"] == STATUS_VERIFIED_ACTION
    assert res["validation_score"] >= 0.85
    assert 10 in res["context_segment_ids"]
    assert 12 in res["context_segment_ids"]
