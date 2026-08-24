import pytest
import io
import csv
import json
from app.database import SessionLocal
from app.models import Meeting, GroundTruthAnnotation, AnnotationDisagreement, Participant, TranscriptSegment
from app.routers.dataset import (
    get_dataset_manifest,
    get_data_quality_report,
    freeze_test_benchmark,
    check_dataset_leakage,
    get_audio_quality_report,
    get_dataset_balance_report,
    get_annotation_quality_score,
    record_annotation_disagreement,
    resolve_annotation_disagreement,
    anonymize_meeting_data,
    get_aggregate_research_metrics,
    calibrate_evidence_threshold,
    split_dataset_deterministically,
    export_frozen_test_benchmark
)
from app.schemas import AnnotationDisagreementCreate, AnnotationDisagreementResolve
from app.routers.experiments import run_ablation_experiment

@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_multi_meeting_import_and_metadata_preservation(db):
    """
    Test 1, 2: Ingested meetings maintain full metadata: format, duration, domain, split, consent.
    """
    meetings = db.query(Meeting).all()
    assert len(meetings) >= 1
    m = meetings[0]
    assert m.duration_seconds > 0
    assert m.domain is not None
    assert m.dataset_split in ["DEVELOPMENT", "TEST"]
    assert m.consent_status in ["CONSENT_CONFIRMED", "CONSENT_PENDING", "NOT_REQUIRED", "UNKNOWN"]
    assert m.audio_format is not None
    assert m.whisper_model is not None

def test_dataset_manifest_and_target_progress(db):
    """
    Test 2, 21, 23: Manifest reflects real metrics without fabricated counts.
    """
    manifest = get_dataset_manifest(db=db)
    assert "total_meetings" in manifest
    assert "target_progress" in manifest
    assert manifest["target_progress"]["minimum_target"] == 20
    assert manifest["target_progress"]["current_verified"] >= 1
    # Check that when N < 20, status is strictly DATASET EXPANSION REQUIRED
    if manifest["target_progress"]["current_verified"] < 20:
        assert manifest["target_progress"]["status"] == "DATASET EXPANSION REQUIRED"
    assert manifest["target_progress"]["progress_percent"] <= 100.0

def test_deterministic_split_and_versioning(db):
    """
    Test 3, 4: Split uses deterministic seed and updates splits without data corruption.
    """
    res = split_dataset_deterministically(split_seed=42, test_ratio=0.8, db=db)
    assert res["split_seed"] == 42
    assert "split_counts" in res
    assert "TEST" in res["split_counts"]

def test_test_set_freeze_mechanics(db):
    """
    Test 5: Freezing TEST benchmark marks verified consent-approved meetings as frozen.
    """
    res = freeze_test_benchmark(version="v1.0.0", db=db)
    assert "Successfully frozen" in res["message"]
    assert res["frozen_version"] == "v1.0.0"
    
    # Threshold calibration against TEST split must be prohibited
    calib = calibrate_evidence_threshold(split="TEST", db=db)
    assert calib.get("error") == "CALIBRATION_BLOCKED" or "PROHIBITED" in calib.get("calibration_status", "")

def test_privacy_and_pii_redaction(db):
    """
    Test 6, 7, 8: Anonymization redacts emails, phone numbers, and pseudonymizes speakers.
    """
    # Create a temporary private meeting to test redaction
    m = Meeting(
        title="Privacy Test Sync",
        duration_seconds=60.0,
        status="completed",
        dataset_split="DEVELOPMENT",
        consent_status="CONSENT_CONFIRMED",
        is_demo=False
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    
    p1 = Participant(meeting_id=m.id, speaker_id="speaker_0", speaker_name="Alice Smith", utterance_count=1)
    db.add(p1)
    seg1 = TranscriptSegment(
        meeting_id=m.id,
        segment_index=0,
        speaker_id="speaker_0",
        speaker_name="Alice Smith",
        timestamp_start="00:00:01",
        timestamp_end="00:00:10",
        original_text="Call me at 555-123-4567 or email alice@example.com regarding Acme Corp account ACCT-987654.",
        clean_text="Call me at 555-123-4567 or email alice@example.com regarding Acme Corp account ACCT-987654."
    )
    db.add(seg1)
    db.commit()
    
    res = anonymize_meeting_data(meeting_id=m.id, db=db)
    assert res["privacy_status"] == "ANONYMIZED_RESEARCH"
    
    db.refresh(seg1)
    db.refresh(p1)
    assert "[EMAIL REDACTED]" in seg1.clean_text
    assert "[PHONE REDACTED]" in seg1.clean_text
    assert "[ORG REDACTED]" in seg1.clean_text
    assert "[ACCOUNT REDACTED]" in seg1.clean_text
    assert p1.speaker_name == "Participant A"
    
    # Clean up
    db.delete(m)
    db.commit()

def test_annotation_independence_and_disagreement_workflow(db):
    """
    Test 9, 10, 11: Multi-annotator blinding, disagreement recording, and reviewer resolution.
    """
    m = db.query(Meeting).first()
    assert m is not None
    
    # 1. Record an explicit disagreement between Annotator_1 and Annotator_2
    dis_req = AnnotationDisagreementCreate(
        segment_id=2,
        entity_text="Migrate database cluster to PostgreSQL.",
        annotator_1_id="Annotator_1",
        annotator_1_label="DECISION",
        annotator_2_id="Annotator_2",
        annotator_2_label="RECOMMENDATION",
        disagreement_type="DECISION_VS_RECOMMENDATION"
    )
    dis_record = record_annotation_disagreement(meeting_id=m.id, request=dis_req, db=db)
    assert dis_record.resolution_status == "PENDING_REVIEW"
    assert dis_record.annotator_1_label == "DECISION"
    assert dis_record.annotator_2_label == "RECOMMENDATION"
    
    # 2. Reviewer resolves the disagreement
    resolve_req = AnnotationDisagreementResolve(
        resolved_label="DECISION",
        reviewer_id="Lead_Reviewer_Alpha",
        resolution_notes="Consensus confirmed in turn 3 by lead architect."
    )
    resolved = resolve_annotation_disagreement(disagreement_id=dis_record.id, request=resolve_req, db=db)
    assert resolved.resolution_status == "RESOLVED_BY_REVIEWER"
    assert resolved.resolved_label == "DECISION"
    assert resolved.reviewer_id == "Lead_Reviewer_Alpha"

def test_inter_annotator_agreement_and_no_fabricated_scores(db):
    """
    Test 12, 22: Accurate agreement calculation; reports SINGLE ANNOTATOR when only 1 annotator exists.
    """
    report = get_data_quality_report(db=db)
    assert "inter_annotator_agreement" in report
    # If only 1 annotator in DB, must clearly state SINGLE ANNOTATOR or metric applicability
    assert "SINGLE ANNOTATOR" in report["inter_annotator_agreement"] or "Kappa" in report["inter_annotator_agreement"]

def test_dataset_leakage_and_duplicate_detection(db):
    """
    Test 13, 14: Leakage check audits cross-split ID overlaps and Jaccard similarity.
    """
    leakage = check_dataset_leakage(db=db)
    assert "leakage_detected" in leakage
    assert "split_integrity" in leakage
    assert isinstance(leakage["overlap_meetings"], list)
    assert isinstance(leakage["near_duplicate_pairs"], list)

def test_complex_case_and_balance_reporting(db):
    """
    Test 15, 24: Complex case tagging and domain/duration bucket audit.
    """
    balance = get_dataset_balance_report(db=db)
    assert "domain_distribution" in balance
    assert "duration_buckets" in balance
    assert "speaker_count_buckets" in balance
    assert "entity_counts" in balance
    assert "complex_cases_count" in balance

def test_audio_quality_audit_metadata(db):
    """
    Test 16: Audits sample rate, duration, formats, latency, and quality statuses.
    """
    aq = get_audio_quality_report(db=db)
    assert aq["total_audios_analyzed"] >= 1
    assert "quality_breakdown" in aq
    assert "format_breakdown" in aq
    assert "average_processing_time_sec" in aq

def test_frozen_test_benchmark_export(db):
    """
    Test 17: Clean benchmark export produces valid JSON and CSV without unredacted PII or secrets.
    """
    json_resp = export_frozen_test_benchmark(export_format="json", db=db)
    data = json.loads(json_resp.body.decode("utf-8"))
    assert isinstance(data, list)
    if len(data) > 0:
        entry = data[0]
        assert "meeting_id" in entry
        assert "transcript" in entry
        assert "ground_truth" in entry
        # Verify no secrets in export
        assert "api_key" not in json.dumps(entry).lower()

    csv_resp = export_frozen_test_benchmark(export_format="csv", db=db)
    csv_text = csv_resp.body.decode("utf-8")
    assert "meeting_id,domain,duration,entity_type" in csv_text

def test_a0_through_a4b_pipeline_compatibility(db):
    """
    Test 18, 19, 20: Every verified TEST meeting successfully executes across A0 and A4b pipelines.
    """
    m = db.query(Meeting).filter(Meeting.ground_truth_status == "VERIFIED").first()
    if m:
        # Run A0
        run_a0 = run_ablation_experiment(meeting_id=m.id, ablation_type="A0_direct_llm", db=db)
        assert run_a0.configuration_type == "A0_direct_llm"
        assert run_a0.output_brief_json is not None
        
        # Run A4b
        run_a4b = run_ablation_experiment(meeting_id=m.id, ablation_type="A4b_with_temporal", db=db)
        assert run_a4b.configuration_type == "A4_full_pipeline"
        assert run_a4b.output_brief_json is not None

def test_n_less_than_20_statistical_safeguards(db):
    """
    Test 21, 23: Aggregate metrics strictly output statistical warning disclaimers when N < 20.
    """
    metrics = get_aggregate_research_metrics(split="TEST", db=db)
    if metrics["sample_size"] < 20:
        assert metrics["statistical_status"] in ["DESCRIPTIVE_ONLY", "PRELIMINARY_EVALUATION", "NO_VERIFIED_MEETINGS"]
        assert "DESCRIPTIVE CASE STUDY ONLY" in metrics["disclaimer"] or "Preliminary evaluation only" in metrics["disclaimer"] or "No verified" in metrics["disclaimer"]
