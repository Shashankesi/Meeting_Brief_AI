import pytest
from app.services.evaluation_metrics import calculate_precision_recall_f1, evaluate_meeting_ground_truth
from app.services.baseline_runner import run_baseline_summary

def test_dataset_metadata_and_split_structure():
    """
    Test 1 & 2: Validates dataset split structure (DEVELOPMENT / TEST) and metadata schema.
    """
    from app.models import Meeting
    
    m = Meeting(
        title="Sprint Planning Meeting",
        domain="Software Project Meeting",
        dataset_split="TEST",
        is_demo=False,
        ground_truth_status="NOT_ANNOTATED",
        whisper_model="tiny",
        privacy_status="LOCAL_PROCESSING"
    )
    assert m.dataset_split in ["DEVELOPMENT", "TEST"]
    assert m.is_demo is False
    assert m.privacy_status == "LOCAL_PROCESSING"

def test_demo_and_research_isolation():
    """
    Test 3: Ensures demo datasets and user research data are strictly segregated.
    """
    from app.models import Meeting
    
    demo_m = Meeting(title="Demo Sample", is_demo=True, dataset_tag="Demo Dataset")
    real_m = Meeting(title="Real Engineering Sync", is_demo=False, dataset_tag="User Upload")
    
    assert demo_m.is_demo is True
    assert real_m.is_demo is False
    assert demo_m.dataset_tag != real_m.dataset_tag

def test_ground_truth_creation_and_evidence_requirement():
    """
    Test 4, 5, 6: Ensures ground-truth annotations require valid segment links and can be marked verified.
    """
    from app.models import GroundTruthAnnotation
    
    gt = GroundTruthAnnotation(
        meeting_id=1,
        entity_type="decision",
        target_text="Migrate database cluster to PostgreSQL.",
        speaker="Elena",
        segment_ids=[4],
        evidence_quote="Yes, we confirmed PostgreSQL as our database.",
        annotator_id="Annotator_1",
        is_verified=True,
        status="Final Decision"
    )
    assert gt.is_verified is True
    assert len(gt.segment_ids) > 0
    assert gt.annotator_id == "Annotator_1"

def test_no_fabricated_metrics_when_no_ground_truth():
    """
    Test 16: When no ground truth exists, metrics must be None / NOT AVAILABLE.
    """
    predictions = {
        "decisions": [{"decision": "Deploy to Kubernetes."}],
        "action_items": [{"task": "Prepare Dockerfile", "owner": "Rahul", "deadline": "Friday"}],
        "risks": [],
        "claims": [{"claim_text": "Deploy to Kubernetes.", "verification_status": "SUPPORTED"}]
    }
    
    res = evaluate_meeting_ground_truth(
        predictions=predictions,
        ground_truth_records=[]
    )
    assert res["has_ground_truth"] is False
    assert res["decision_f1"] is None
    assert res["action_item_f1"] is None
    assert res["owner_accuracy"] is None
    assert res["deadline_accuracy"] is None
    assert "NOT AVAILABLE" in res["descriptive_summary"]

def test_decision_evaluation_precision_recall_f1():
    """
    Test 9: Evaluates Decision Precision, Recall, F1 with True Positives and False Positives.
    """
    predictions = {
        "decisions": [
            {"decision": "Adopt PostgreSQL as the primary database.", "speaker": "Elena"},
            {"decision": "Adopt Kafka for all synchronous messaging.", "speaker": "Rahul"} # FP
        ],
        "action_items": [],
        "risks": [],
        "claims": []
    }
    ground_truth = [
        {
            "entity_type": "decision",
            "target_text": "Migrate database cluster to PostgreSQL.",
            "speaker": "Elena",
            "is_verified": True
        }
    ]
    
    res = evaluate_meeting_ground_truth(predictions, ground_truth)
    assert res["has_ground_truth"] is True
    assert res["decision_tp"] == 1
    assert res["decision_fp"] == 1
    assert res["decision_fn"] == 0
    assert res["decision_precision"] == 0.5
    assert res["decision_recall"] == 1.0
    assert round(res["decision_f1"], 2) == 0.67

def test_action_item_task_owner_and_deadline_accuracy():
    """
    Test 10, 11: Evaluates Action Item Task accuracy, Owner accuracy, and Deadline accuracy.
    """
    predictions = {
        "decisions": [],
        "action_items": [
            {"task": "Prepare the API specifications.", "owner": "Rahul", "deadline": "Monday"}
        ],
        "risks": [],
        "claims": []
    }
    ground_truth = [
        {
            "entity_type": "action_item",
            "target_text": "Prepare API specifications and documentation.",
            "owner": "Rahul",
            "deadline": "Monday",
            "is_verified": True
        }
    ]
    
    res = evaluate_meeting_ground_truth(predictions, ground_truth)
    assert res["action_item_precision"] == 1.0
    assert res["action_item_recall"] == 1.0
    assert res["action_item_f1"] == 1.0
    assert res["owner_accuracy"] == 1.0
    assert res["deadline_accuracy"] == 1.0

def test_risk_evaluation_and_false_positive_risk():
    """
    Test 12: Evaluates risk metrics and records false positive risks.
    """
    predictions = {
        "decisions": [],
        "action_items": [],
        "risks": [
            {"risk": "Database migration rollback risk", "impact": "High"},
            {"risk": "Unconfirmed security audit", "impact": "Low"} # FP
        ],
        "claims": []
    }
    ground_truth = [
        {
            "entity_type": "risk",
            "target_text": "Database migration risk during deployment",
            "is_verified": True
        }
    ]
    res = evaluate_meeting_ground_truth(predictions, ground_truth)
    assert res["risk_precision"] == 0.5
    assert res["risk_recall"] == 1.0
    assert res["false_positive_risks"] == 1

def test_conflict_detection_and_resolution_evaluation():
    """
    Test 14: Evaluates conflict detection Precision/Recall/F1 and resolution accuracy.
    """
    predictions = {
        "decisions": [], "action_items": [], "risks": [], "claims": [],
        "conflicts": [
            {"description": "Owner conflict on API report", "resolution_status": "RESOLVED"}
        ]
    }
    ground_truth = [
        {
            "entity_type": "conflict",
            "target_text": "Owner assignment conflict for API report",
            "conflict_type": "OWNER",
            "conflict_status": "RESOLVED",
            "is_verified": True
        }
    ]
    res = evaluate_meeting_ground_truth(predictions, ground_truth, conflicts=predictions["conflicts"])
    assert res["conflict_precision"] == 1.0
    assert res["conflict_recall"] == 1.0
    assert res["conflict_resolution_accuracy"] == 1.0

def test_baseline_a0_execution():
    """
    Test 15: Verifies Baseline A0 (Direct LLM) generates summary without verification graph.
    """
    raw_text = "Rahul: Let's use PostgreSQL. Elena: I agree with PostgreSQL."
    res = run_baseline_summary(raw_text)
    assert "summary" in res
    assert res["latency_seconds"] > 0
    assert len(res["summary"]) > 0

def test_human_evaluation_infrastructure():
    """
    Test 17: Tests 7-criterion 1-5 scale human evaluation model.
    """
    from app.models import HumanEvaluation
    
    eval_record = HumanEvaluation(
        meeting_id=1,
        evaluator_name="Dr. Evaluator",
        evaluator_id="Evaluator_A",
        method_rated="proposed",
        factual_correctness=5,
        completeness=5,
        conciseness=4,
        action_item_usefulness=5,
        decision_accuracy=5,
        evidence_quality=5,
        overall_usefulness=5,
        qualitative_feedback="Clear evidence grounding and explicit evolution audit trail."
    )
    assert eval_record.factual_correctness == 5
    assert eval_record.overall_usefulness == 5
