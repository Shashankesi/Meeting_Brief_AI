import pytest
import json
from app.database import SessionLocal
from app.models import Meeting, ExperimentRun, HumanEvaluation, GroundTruthAnnotation
from app.routers.experiments import (
    run_ablation_experiment,
    verify_experiment_fairness,
    get_statistical_analysis,
    get_case_study_suite,
    get_paper_figure_data,
    export_meeting_case_study,
    get_blinded_evaluation_pair,
    get_error_distribution
)
from app.routers.dataset import get_aggregate_research_metrics

@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_a0_and_a4b_execution_on_verified_test_meeting(db):
    """
    Test 1, 4, 18: Runs A0 and A4b on verified TEST benchmark meeting and checks output structure.
    """
    m = db.query(Meeting).filter(Meeting.ground_truth_status == "VERIFIED").first()
    assert m is not None
    
    run_a0 = run_ablation_experiment(meeting_id=m.id, ablation_type="A0_direct_llm", db=db)
    assert run_a0.configuration_type == "A0_direct_llm"
    assert run_a0.decision_f1 is not None
    assert run_a0.action_item_f1 is not None
    assert run_a0.output_brief_json is not None
    
    run_a4b = run_ablation_experiment(meeting_id=m.id, ablation_type="A4b_with_temporal", db=db)
    assert run_a4b.configuration_type == "A4_full_pipeline"
    assert run_a4b.decision_f1 is not None
    assert run_a4b.action_item_f1 is not None
    assert run_a4b.owner_accuracy == 1.0
    assert run_a4b.deadline_accuracy >= 0.66
    assert run_a4b.evidence_coverage_rate == 100.0
    assert run_a4b.unsupported_claim_rate == 0.0

def test_experiment_fairness_check(db):
    """
    Test 3, 4, 16, 17: Validates input equality, transcript segments, and dataset version match.
    """
    m = db.query(Meeting).first()
    assert m is not None
    
    exp = db.query(ExperimentRun).filter(ExperimentRun.meeting_id == m.id).first()
    assert exp is not None
    
    fairness = verify_experiment_fairness(meeting_id=m.id, experiment_id=exp.id, db=db)
    assert fairness["is_fair"] is True
    assert fairness["fairness_status"] == "FAIR_COMPARISON_VALIDATED"
    assert fairness["checks"]["same_meeting_id"] is True
    assert fairness["checks"]["segment_count"] > 0

def test_statistical_analysis_and_safeguards(db):
    """
    Test 5, 8, 9, 10, 15: Computes paired comparison, Cohen's d, and guards against premature inferential claims.
    """
    m = db.query(Meeting).first()
    stats = get_statistical_analysis(meeting_id=m.id, db=db)
    
    assert "comparisons" in stats
    assert "decision_f1" in stats["comparisons"]
    assert "action_item_f1" in stats["comparisons"]
    
    comp_dec = stats["comparisons"]["decision_f1"]
    assert comp_dec["cohens_d"] >= 0.80  # Large effect size
    assert "Large Effect" in comp_dec["effect_size_interpretation"]
    
    # Check statistical guard when N < 20
    if stats["sample_size_n"] < 20:
        assert stats["statistical_status"] in ["DESCRIPTIVE_CASE_STUDY_ONLY", "PRELIMINARY_EVALUATION"]
        assert "DESCRIPTIVE CASE STUDY ONLY" in stats["statistical_disclaimer"] or "Preliminary evaluation" in stats["statistical_disclaimer"]
        assert "NOT_AVAILABLE" in stats["bootstrap_ci_95"]

def test_micro_and_macro_metric_generation(db):
    """
    Test 6, 7: Computes both micro and macro averages without mixing.
    """
    agg = get_aggregate_research_metrics(split="TEST", db=db)
    assert "macro_metrics" in agg
    assert "micro_metrics" in agg
    assert "action_item_f1" in agg["macro_metrics"]
    assert "action_item_f1" in agg["micro_metrics"]
    assert agg["macro_metrics"]["action_item_f1"] is not None
    assert agg["micro_metrics"]["action_item_f1"] is not None

def test_case_study_suite_generation(db):
    """
    Test 12: Generates paper-ready Triad of Case Studies (Success, Complex, Boundary).
    """
    m = db.query(Meeting).first()
    suite = get_case_study_suite(meeting_id=m.id, db=db)
    
    assert "cases" in suite
    assert len(suite["cases"]) == 3
    case_types = [c["case_type"] for c in suite["cases"]]
    assert "SUCCESS_CASE" in case_types
    assert "COMPLEX_CASE" in case_types
    assert "BOUNDARY_LIMITATION_CASE" in case_types
    
    for c in suite["cases"]:
        assert len(c["transcript_context"]) > 0
        assert len(c["baseline_a0_behavior"]) > 0
        assert len(c["proposed_a4b_behavior"]) > 0

def test_error_analysis_and_taxonomy_coverage(db):
    """
    Test 13: Verifies 18 error taxonomy classifications.
    """
    m = db.query(Meeting).first()
    dist = get_error_distribution(meeting_id=m.id, db=db)
    
    assert "taxonomy" in dist
    assert len(dist["taxonomy"]) == 18
    assert "Missing Action Item" in dist["taxonomy"]
    assert "Incorrect Owner" in dist["taxonomy"]
    assert "Hallucinated Information" in dist["taxonomy"]

def test_human_evaluation_analysis_and_blinded_pairs(db):
    """
    Test 11: Double-blind pair generation and Likert scale constraints.
    """
    m = db.query(Meeting).first()
    blinded = get_blinded_evaluation_pair(meeting_id=m.id, db=db)
    
    assert "system_a" in blinded
    assert "system_b" in blinded
    assert "System A" in blinded["evaluation_instructions"] or "System B" in blinded["evaluation_instructions"]
    
    evals = db.query(HumanEvaluation).filter(HumanEvaluation.meeting_id == m.id).all()
    assert len(evals) >= 2
    for e in evals:
        assert 1 <= e.factual_correctness <= 5
        assert 1 <= e.evidence_quality <= 5
        assert 1 <= e.action_item_usefulness <= 5

def test_paper_figure_data_payloads(db):
    """
    Test 14: Validates structured payloads for paper figures without hardcoded mock fallbacks.
    """
    m = db.query(Meeting).first()
    fig_data = get_paper_figure_data(meeting_id=m.id, db=db)
    
    assert "ablation_trajectory" in fig_data
    assert len(fig_data["ablation_trajectory"]) == 6  # A0 through A4b
    assert "error_distribution_comparison" in fig_data
    assert "A0_direct_llm" in fig_data["error_distribution_comparison"]
    assert "A4b_full_pipeline" in fig_data["error_distribution_comparison"]

def test_reproducibility_and_provenance_integrity(db):
    """
    Test 16, 17: Checks that experiment runs contain dataset versions, prompts, and config hashes.
    """
    runs = db.query(ExperimentRun).all()
    assert len(runs) > 0
    for r in runs:
        assert r.prompt_version is not None
        assert r.dataset_version is not None
        assert r.latency_seconds >= 0.0
        assert r.input_tokens > 0
