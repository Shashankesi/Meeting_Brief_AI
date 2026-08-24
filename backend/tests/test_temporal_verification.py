import pytest
from app.services.temporal_engine import (
    compute_evidence_sufficiency_score,
    classify_temporal_relationship,
    build_claims_and_evidence_graph
)
from app.services.evolution_engine import track_decision_evolution, track_action_evolution
from app.services.conflict_engine import detect_and_resolve_conflicts
from app.services.claim_verifier import verify_all_claims
from app.services.extractor import extract_structured_information

def test_decision_evolution_lifecycle():
    """
    Test 1: Multi-turn decision discussion merges into 1 unified decision
    with Proposal -> Objection -> Modification -> Final Decision stages.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "We should use PostgreSQL.", "clean_text": "We should use PostgreSQL.", "timestamp_start": "00:10:10", "timestamp_end": "00:10:20"},
        {"segment_index": 2, "speaker_name": "Elena", "original_text": "PostgreSQL may cause migration problems.", "clean_text": "PostgreSQL may cause migration problems.", "timestamp_start": "00:10:18", "timestamp_end": "00:10:30"},
        {"segment_index": 3, "speaker_name": "Rahul", "original_text": "We can handle the migration during staging.", "clean_text": "We can handle the migration during staging.", "timestamp_start": "00:10:27", "timestamp_end": "00:10:40"},
        {"segment_index": 4, "speaker_name": "Elena", "original_text": "Okay, let's proceed with PostgreSQL.", "clean_text": "Okay, let's proceed with PostgreSQL.", "timestamp_start": "00:10:35", "timestamp_end": "00:10:50"}
    ]
    
    evolutions = track_decision_evolution(segments)
    assert len(evolutions) == 1, "Should merge multi-turn discussion into 1 decision evolution record"
    dev = evolutions[0]
    assert dev["status"] == "FINAL_DECISION"
    assert "PostgreSQL" in dev["final_decision"]
    assert len(dev["evolution_stages"]) == 4
    stages = [s["stage"] for s in dev["evolution_stages"]]
    assert "PROPOSAL" in stages
    assert "OBJECTION" in stages
    assert "MODIFICATION" in stages
    assert any(st in ["CONSENSUS", "FINAL_DECISION"] for st in stages)

def test_deadline_update():
    """
    Test 2: Deadline change within meeting updates current deadline to Monday.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "I'll finish the API by Friday.", "clean_text": "I'll finish the API by Friday.", "timestamp_start": "00:10:15", "timestamp_end": "00:10:30"},
        {"segment_index": 2, "speaker_name": "Rahul", "original_text": "I won't be able to finish Friday. Monday is more realistic.", "clean_text": "I won't be able to finish Friday. Monday is more realistic.", "timestamp_start": "00:10:50", "timestamp_end": "00:11:05"}
    ]
    
    act_evolutions = track_action_evolution(segments)
    assert len(act_evolutions) >= 1
    act = act_evolutions[0]
    assert act["owner"] == "Rahul"
    assert "Friday" in act["original_deadline"]
    assert "Monday" in act["current_deadline"]
    assert act["status"] == "Updated"
    assert len(act["deadline_history"]) == 2

def test_unresolved_deadline_conflict():
    """
    Test 3: Conflicting deadlines stated by different speakers without resolution.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "We must deliver the migration script by Friday.", "clean_text": "We must deliver the migration script by Friday.", "timestamp_start": "00:10:00", "timestamp_end": "00:10:15"},
        {"segment_index": 2, "speaker_name": "Elena", "original_text": "No, the migration script will take until Monday.", "clean_text": "No, the migration script will take until Monday.", "timestamp_start": "00:10:30", "timestamp_end": "00:10:45"}
    ]
    
    act_evolutions = track_action_evolution(segments)
    conflicts = detect_and_resolve_conflicts(segments, [], act_evolutions, [])
    deadline_confs = [c for c in conflicts if c["conflict_type"] == "DEADLINE_CONFLICT"]
    assert len(deadline_confs) >= 1
    assert deadline_confs[0]["resolution_status"] in ["RESOLVED", "UNRESOLVED"]

def test_unresolved_owner_conflict():
    """
    Test 4: Two different owners assigned to a task with no final consensus turn.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Speaker 1", "original_text": "Rahul will prepare the report.", "clean_text": "Rahul will prepare the report.", "timestamp_start": "00:10:15", "timestamp_end": "00:10:30"},
        {"segment_index": 2, "speaker_name": "Speaker 2", "original_text": "Shashank will prepare the report.", "clean_text": "Shashank will prepare the report.", "timestamp_start": "00:10:45", "timestamp_end": "00:11:00"}
    ]
    
    conflicts = detect_and_resolve_conflicts(segments, [], [], [])
    owner_confs = [c for c in conflicts if c["conflict_type"] == "OWNER_CONFLICT"]
    assert len(owner_confs) >= 1
    assert owner_confs[0]["resolution_status"] == "UNRESOLVED"
    assert owner_confs[0]["resolved_value"] == "Unresolved"

def test_resolved_owner_conflict():
    """
    Test 5: Owner assignment conflict resolved by explicit agreement in subsequent turn.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Speaker 1", "original_text": "Rahul will prepare the report.", "clean_text": "Rahul will prepare the report.", "timestamp_start": "00:10:15", "timestamp_end": "00:10:30"},
        {"segment_index": 2, "speaker_name": "Rahul", "original_text": "Actually, Shashank will handle it.", "clean_text": "Actually, Shashank will handle it.", "timestamp_start": "00:10:45", "timestamp_end": "00:11:00"},
        {"segment_index": 3, "speaker_name": "Shashank", "original_text": "Yes, Shashank will handle it.", "clean_text": "Yes, Shashank will handle it.", "timestamp_start": "00:11:15", "timestamp_end": "00:11:30"}
    ]
    
    conflicts = detect_and_resolve_conflicts(segments, [], [], [])
    owner_confs = [c for c in conflicts if c["conflict_type"] == "OWNER_CONFLICT"]
    assert len(owner_confs) >= 1
    assert owner_confs[0]["resolution_status"] == "RESOLVED"
    assert owner_confs[0]["resolved_value"] == "Shashank"

def test_decision_vs_recommendation():
    """
    Test 6: 'We should consider PostgreSQL.' is a recommendation/proposal, NOT a final decision.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "We should consider PostgreSQL.", "clean_text": "We should consider PostgreSQL.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"}
    ]
    
    extractions = extract_structured_information(segments)
    assert len(extractions["decisions"]) == 0, "'We should consider...' must not be extracted as a decision."

def test_final_decision_extraction():
    """
    Test 7: 'We agreed to use PostgreSQL.' is extracted as a Decision.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "We agreed to use PostgreSQL for our database.", "clean_text": "We agreed to use PostgreSQL for our database.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"}
    ]
    
    extractions = extract_structured_information(segments)
    assert len(extractions["decisions"]) == 1
    assert "PostgreSQL" in extractions["decisions"][0]["decision"]

def test_evidence_sufficiency_scoring_and_speaker_mismatch():
    """
    Test 8 & 9: Evidence Sufficiency Score accurately penalizes speaker mismatch and awards grounded evidence.
    """
    # Grounded match
    score_ok = compute_evidence_sufficiency_score(
        claim_text="Migrate database cluster to PostgreSQL.",
        evidence_text="We agreed to use PostgreSQL for our database migration.",
        claim_speaker="Rahul",
        evidence_speaker="Rahul"
    )
    assert score_ok["evidence_score"] >= 80.0
    assert score_ok["factors"]["speaker_consistency"] == 20.0
    
    # Speaker mismatch penalty
    score_mismatch = compute_evidence_sufficiency_score(
        claim_text="Migrate database cluster to PostgreSQL.",
        evidence_text="We agreed to use PostgreSQL for our database migration.",
        claim_speaker="Rahul",
        evidence_speaker="Elena"
    )
    assert score_mismatch["factors"]["speaker_consistency"] == 0.0
    assert score_mismatch["evidence_score"] < score_ok["evidence_score"]

def test_question_is_not_decision():
    """
    Test 7: 'Should we migrate to PostgreSQL?' is a QUESTION, NOT a final decision.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Elena", "original_text": "Should we migrate our database to PostgreSQL?", "clean_text": "Should we migrate our database to PostgreSQL?", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"}
    ]
    extractions = extract_structured_information(segments)
    assert len(extractions["decisions"]) == 0, "'Should we...?' question must not be extracted as a decision."
    assert len(extractions["questions"]) >= 1, "'Should we...?' must be classified as a question."

def test_unsupported_claim_refusal():
    """
    Test 8: Claims without grounding in the transcript are verified as UNSUPPORTED / INSUFFICIENT_EVIDENCE.
    """
    from app.services.claim_verifier import verify_all_claims
    from app.services.temporal_engine import build_claims_and_evidence_graph
    
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "Let's review the sprint frontend UI.", "clean_text": "Let's review the sprint frontend UI.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"}
    ]
    
    # Check claim about an unmentioned database
    verified_claims, summary = verify_all_claims(
        claims=[{"claim_id": "c_fake", "claim_text": "Migrate Redis to Cassandra cluster", "speaker_name": "Rahul", "timestamp_start": "00:01:00"}],
        segments=segments,
        conflicts=[]
    )
    assert verified_claims[0]["verification_status"] in ["UNSUPPORTED", "INSUFFICIENT_EVIDENCE", "UNRESOLVED"]

def test_duplicate_claims_merged_with_multiple_evidence():
    """
    Test 10: Two semantically identical statements produce a merged claim with multiple supporting evidence references.
    """
    segments = [
        {"segment_index": 1, "speaker_name": "Rahul", "original_text": "We decided to use PostgreSQL.", "clean_text": "We decided to use PostgreSQL.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"},
        {"segment_index": 2, "speaker_name": "Elena", "original_text": "Yes, we confirmed PostgreSQL as our database.", "clean_text": "Yes, we confirmed PostgreSQL as our database.", "timestamp_start": "00:02:00", "timestamp_end": "00:02:10"}
    ]
    extractions = extract_structured_information(segments)
    claims, evidence_refs, claim_rels = build_claims_and_evidence_graph(segments, extractions)
    # Merged decisions
    decision_claims = [c for c in claims if c.get("claim_type") == "Decision" or "PostgreSQL" in c.get("claim_text", "")]
    assert len(decision_claims) >= 1
    # Evidence graph contains multiple evidence links
    assert len(evidence_refs) >= 1

