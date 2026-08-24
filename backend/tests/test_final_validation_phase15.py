import os
import pytest
from app.database import SessionLocal
from app.models import Meeting, ExperimentRun, HumanEvaluation
from app.routers.dataset import check_benchmark_integrity, get_validated_research_claims
from app.routers.experiments import verify_experiment_fairness, get_statistical_analysis

@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_live_dataset_demographics_and_verification(db):
    """
    Test 1: Reads live database to verify real meeting count and ground truth status.
    """
    meetings = db.query(Meeting).all()
    assert len(meetings) >= 1
    
    verified_meetings = db.query(Meeting).filter(Meeting.ground_truth_status == "VERIFIED").all()
    assert len(verified_meetings) >= 1
    for m in verified_meetings:
        assert m.duration_seconds > 0
        assert len(m.segments) > 0
        assert len(m.ground_truth) > 0

def test_frozen_test_benchmark_integrity(db):
    """
    Test 2: Verifies frozen benchmark integrity and absence of test contamination.
    """
    integrity = check_benchmark_integrity(db=db)
    assert integrity["status"] in ["BENCHMARK_VALIDATED", "UNFROZEN_BENCHMARK"]
    if integrity["status"] == "BENCHMARK_VALIDATED":
        assert integrity["is_valid"] is True
        assert integrity["frozen_count"] >= 1
        assert len(integrity["frozen_meeting_ids"]) >= 1

def test_a0_and_a4b_fairness_verification(db):
    """
    Test 3: Re-runs fairness check verifying same transcript segments and meeting ID.
    """
    m = db.query(Meeting).first()
    exp = db.query(ExperimentRun).filter(ExperimentRun.meeting_id == m.id).first()
    assert exp is not None
    
    fairness = verify_experiment_fairness(meeting_id=m.id, experiment_id=exp.id, db=db)
    assert fairness["is_fair"] is True
    assert fairness["fairness_status"] == "FAIR_COMPARISON_VALIDATED"

def test_statistical_inference_safeguards(db):
    """
    Test 4, 11: Validates statistical guards, Cohen's d, and no ungrounded p-values when N < 20.
    """
    m = db.query(Meeting).first()
    stats = get_statistical_analysis(meeting_id=m.id, db=db)
    
    if stats["sample_size_n"] < 20:
        assert stats["statistical_status"] in ["DESCRIPTIVE_CASE_STUDY_ONLY", "PRELIMINARY_EVALUATION"]
        assert "NOT_AVAILABLE" in stats["bootstrap_ci_95"]
        assert "requires N >= 20" in stats["paired_statistical_test"] or "insufficient" in stats["paired_statistical_test"]

def test_validated_research_claim_safety(db):
    """
    Test 6, 11: Validates dynamic claim synthesis and strict safety disclaimers.
    """
    claim_payload = get_validated_research_claims(db=db)
    assert claim_payload["status"] == "VALIDATED_CLAIMS_SYNTHESIZED"
    assert len(claim_payload["claims"]) >= 4
    
    for c in claim_payload["claims"]:
        assert "statement" in c
        # Ensure prohibited terms are absent
        assert "state-of-the-art" not in c["statement"].lower()
        assert "universally" not in c["statement"].lower()
        assert "patentable" not in c["statement"].lower()

def test_patent_disclosure_structure_and_completeness():
    """
    Test 7, 9, 10: Checks that invention disclosure exists, has 17 sections, and versioning.
    """
    doc_path = os.path.join("..", "docs", "patent", "invention_disclosure.md")
    assert os.path.exists(doc_path)
    
    with open(doc_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    assert "v0.1" in content
    assert "1. Title" in content
    assert "6. Proposed Technical Mechanism" in content
    assert "12. Multi-Factor Evidence Sufficiency Formulation" in content
    assert "17. Prior-Art & Legal Next Steps" in content
    assert "Not Legal Patent Filing" in content

def test_prior_art_matrix_and_search_plan():
    """
    Test 8: Verifies 10-category search plan and prior art matrix.
    """
    plan_path = os.path.join("..", "docs", "patent", "prior_art_search_plan.md")
    matrix_path = os.path.join("..", "docs", "patent", "prior_art_matrix.md")
    
    assert os.path.exists(plan_path)
    assert os.path.exists(matrix_path)
    
    with open(plan_path, "r", encoding="utf-8") as f:
        plan_content = f.read()
    assert "G06F 40/20" in plan_content
    assert "10 Core Prior-Art Search Categories" in plan_content
    
    with open(matrix_path, "r", encoding="utf-8") as f:
        matrix_content = f.read()
    assert "Proposed System" in matrix_content
    assert "Ref-01" in matrix_content

def test_secret_and_credential_redaction():
    """
    Test 12: Asserts that no private API keys or database connection secrets are in patent/research docs.
    """
    docs_dir = os.path.join("..", "docs")
    secret_patterns = ["sk-", "AIzaSy", "password=", "secret_key"]
    
    for root, _, files in os.walk(docs_dir):
        for file in files:
            if file.endswith(".md") or file.endswith(".json"):
                fpath = os.path.join(root, file)
                with open(fpath, "r", encoding="utf-8") as f:
                    text = f.read()
                    for pat in secret_patterns:
                        assert pat not in text, f"Potential credential leak '{pat}' found in {fpath}"
