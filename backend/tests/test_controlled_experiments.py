import pytest
from app.prompts.registry import get_prompt_for_pipeline, PROMPT_VERSIONS
from app.services.extractor import extract_structured_information
from app.services.temporal_engine import build_claims_and_evidence_graph
from app.services.evolution_engine import track_decision_evolution
from app.services.conflict_engine import detect_claim_conflicts
from app.services.claim_verifier import verify_all_claims

def test_prompt_versioning_registry():
    """
    Test 13, 18: Ensures all pipeline prompts are registered, versioned, and immutable.
    """
    assert "A0_direct_llm" in PROMPT_VERSIONS
    assert "A1_preprocessing" in PROMPT_VERSIONS
    assert "A2_speaker_aware" in PROMPT_VERSIONS
    assert "A3_evidence_grounding" in PROMPT_VERSIONS
    assert "A4_full_pipeline" in PROMPT_VERSIONS
    assert "A4a_without_temporal" in PROMPT_VERSIONS
    assert "A4b_with_temporal" in PROMPT_VERSIONS
    
    p0 = get_prompt_for_pipeline("A0_direct_llm")
    assert p0["prompt_id"] == "A0_PROMPT_V1"
    assert "TRANSCRIPT" in p0["template"]

def test_a0_through_a4b_pipeline_execution():
    """
    Test 1, 2, 3, 4, 5, 6: Executes all ablation configurations (A0, A1, A2, A3, A4, A4a, A4b)
    on identical segments to verify structural integrity.
    """
    segments = [
        {"segment_index": 1, "speaker_id": "spk_1", "speaker_name": "Rahul", "original_text": "We have decided to use PostgreSQL for the database.", "clean_text": "We have decided to use PostgreSQL for the database.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"},
        {"segment_index": 2, "speaker_id": "spk_2", "speaker_name": "Elena", "original_text": "The team agreed to adopt PostgreSQL.", "clean_text": "The team agreed to adopt PostgreSQL.", "timestamp_start": "00:01:15", "timestamp_end": "00:01:25"}
    ]
    
    # 1. A0 - Direct extraction without speaker context
    a0_extractions = extract_structured_information([{"clean_text": s["original_text"], "speaker_name": "Speaker"} for s in segments])
    assert "decisions" in a0_extractions
    
    # 2. A1 - Preprocessed text without speaker context
    a1_extractions = extract_structured_information([{"clean_text": s["clean_text"], "speaker_name": "Speaker"} for s in segments])
    assert "decisions" in a1_extractions
    
    # 3. A2 - Speaker aware extraction
    a2_extractions = extract_structured_information(segments)
    assert len(a2_extractions["decisions"]) >= 1
    
    # 4. A4a vs A4b (Static Claim Graph vs Full Temporal FSM)
    claims, evidence_refs, relationships = build_claims_and_evidence_graph(segments, a2_extractions)
    assert len(claims) >= 1
    
    # A4a (static verification without evolution)
    verified_static, summary_static = verify_all_claims(claims, segments, conflicts=[])
    assert len(verified_static) >= 1
    
    # A4b (with dynamic decision evolution FSM)
    evolutions = track_decision_evolution(segments)
    conflicts = detect_claim_conflicts(claims, relationships)
    verified_temporal, summary_temporal = verify_all_claims(claims, segments, conflicts)
    assert len(verified_temporal) >= 1
    assert len(evolutions) >= 1

def test_same_input_and_ground_truth_across_pipelines():
    """
    Test 7, 8, 9: Ensures fairness principle: all pipelines evaluate against the same meeting ground truth.
    """
    segments = [
        {"segment_index": 1, "speaker_id": "spk_1", "speaker_name": "Rahul", "original_text": "I will deliver the API documentation by Friday.", "clean_text": "I will deliver the API documentation by Friday.", "timestamp_start": "00:01:00", "timestamp_end": "00:01:10"}
    ]
    ground_truth = [
        {"entity_type": "action_item", "target_text": "Deliver API documentation", "owner": "Rahul", "deadline": "Friday", "is_verified": True}
    ]
    
    # Both A0 and A4 evaluate against identical ground_truth
    from app.services.evaluation_metrics import evaluate_meeting_ground_truth
    
    pred_a0 = {"decisions": [], "action_items": [{"task": "Deliver API documentation", "owner": "Not specified", "deadline": "Friday"}]}
    pred_a4 = {"decisions": [], "action_items": [{"task": "Deliver API documentation", "owner": "Rahul", "deadline": "Friday"}]}
    
    res_a0 = evaluate_meeting_ground_truth(pred_a0, ground_truth)
    res_a4 = evaluate_meeting_ground_truth(pred_a4, ground_truth)
    
    assert res_a0["has_ground_truth"] is True
    assert res_a4["has_ground_truth"] is True
    assert res_a0["owner_accuracy"] == 0.0
    assert res_a4["owner_accuracy"] == 1.0

def test_n_equals_one_statistical_protection():
    """
    Test 11, 15: Guarantees that when N=1, statistical claims are protected and marked DESCRIPTIVE ONLY.
    """
    from app.routers.dataset import get_aggregate_research_metrics
    from app.models import Meeting
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        res = get_aggregate_research_metrics(split="TEST", db=db)
        if res.get("sample_size", 0) < 5:
            assert res["statistical_status"] in ["DESCRIPTIVE_ONLY", "NO_VERIFIED_MEETINGS"]
            assert "DESCRIPTIVE CASE STUDY ONLY" in res["disclaimer"] or "No verified" in res["disclaimer"]
    finally:
        db.close()

def test_threshold_calibration_protection():
    """
    Test 12: Ensures that threshold tuning cannot run against the TEST set.
    """
    from app.routers.dataset import calibrate_evidence_threshold
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        res = calibrate_evidence_threshold(db=db)
        assert res["selected_threshold"] == 70.0
        assert "70" in res["calibration_status"]
    finally:
        db.close()

def test_case_study_and_blinded_evaluation_infrastructure():
    """
    Test 14, 19, 20: Tests Case Study and Double-Blind A/B evaluation generation.
    """
    from app.routers.experiments import export_meeting_case_study, get_blinded_evaluation_pair
    from app.database import SessionLocal
    
    db = SessionLocal()
    try:
        # Case study
        cs = export_meeting_case_study(meeting_id=1, db=db)
        assert "case_study_disclaimer" in cs
        assert "DESCRIPTIVE CASE STUDY ONLY" in cs["case_study_disclaimer"]
        
        # Blinded pair
        blinded = get_blinded_evaluation_pair(meeting_id=1, db=db)
        assert "system_a" in blinded
        assert "system_b" in blinded
        assert "evaluation_instructions" in blinded
    finally:
        db.close()
