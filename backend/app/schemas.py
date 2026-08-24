from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import datetime

# --- Participants & Segments ---
class ParticipantBase(BaseModel):
    speaker_id: str
    speaker_name: str
    utterance_count: int = 0
    speaking_time_seconds: float = 0.0

class ParticipantOut(ParticipantBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class SpeakerRenameRequest(BaseModel):
    speaker_id: str
    new_name: str

class TranscriptSegmentBase(BaseModel):
    segment_index: int
    speaker_id: str
    speaker_name: str
    timestamp_start: str
    timestamp_end: str
    seconds_start: float = 0.0
    seconds_end: float = 0.0
    original_text: str
    clean_text: str
    topic_label: Optional[str] = None

class TranscriptSegmentOut(TranscriptSegmentBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

# --- Structured Extractions ---
class TopicBase(BaseModel):
    title: str
    description: Optional[str] = None
    start_timestamp: Optional[str] = None
    end_timestamp: Optional[str] = None
    subtopics: List[str] = []
    segment_indices: List[int] = []

class TopicOut(TopicBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class DecisionBase(BaseModel):
    decision: str
    speaker_id: Optional[str] = None
    speaker_name: Optional[str] = None
    timestamp_start: Optional[str] = None
    timestamp_end: Optional[str] = None
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    confidence_score: float = 0.85
    confidence_reason: Optional[str] = None
    validation_status: Optional[str] = "VERIFIED_DECISION"
    validation_score: Optional[float] = 1.0
    validation_reason: Optional[str] = None
    context_segment_ids: List[int] = []

class DecisionOut(DecisionBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class ActionItemBase(BaseModel):
    task: str
    owner: Optional[str] = "Not specified"
    deadline: Optional[str] = "Not specified"
    priority: str = "Medium"
    status: str = "Pending"
    timestamp_start: Optional[str] = None
    timestamp_end: Optional[str] = None
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    confidence_score: float = 0.90
    confidence_reason: Optional[str] = None
    validation_status: Optional[str] = "VERIFIED_ACTION"
    validation_score: Optional[float] = 1.0
    validation_reason: Optional[str] = None
    context_segment_ids: List[int] = []

class ActionItemOut(ActionItemBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class QuestionBase(BaseModel):
    question: str
    asked_by: Optional[str] = None
    is_answered: bool = False
    answer: Optional[str] = None
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    timestamp: Optional[str] = None

class QuestionOut(QuestionBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class RiskBase(BaseModel):
    risk: str
    impact: str = "Medium"
    mentioned_by: Optional[str] = None
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    timestamp: Optional[str] = None

class RiskOut(RiskBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class UnresolvedIssueBase(BaseModel):
    issue: str
    discussed_by: Optional[str] = None
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    timestamp: Optional[str] = None

class UnresolvedIssueOut(UnresolvedIssueBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class FollowUpItemBase(BaseModel):
    item: str
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []

class FollowUpItemOut(FollowUpItemBase):
    id: int
    meeting_id: int
    class Config:
        from_attributes = True

class ClaimVerificationOut(BaseModel):
    id: int
    meeting_id: int
    claim_text: str
    category: str
    support_status: str
    matched_segment_ids: List[int] = []
    matched_quote: Optional[str] = None
    similarity_score: float = 0.0
    verification_notes: Optional[str] = None
    class Config:
        from_attributes = True

# --- Ground Truth & Annotations ---
class GroundTruthAnnotationBase(BaseModel):
    entity_type: str
    target_text: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    priority: Optional[str] = None
    topic: Optional[str] = None
    timestamp_start: Optional[str] = None
    timestamp_end: Optional[str] = None
    segment_ids: List[int] = []
    speaker: Optional[str] = None
    
    # Phase 11 fields
    annotator_id: Optional[str] = "Annotator_1"
    is_verified: bool = False
    evidence_quote: Optional[str] = None
    status: Optional[str] = None
    conflict_type: Optional[str] = None
    conflict_status: Optional[str] = None
    original_deadline: Optional[str] = None
    updated_deadline: Optional[str] = None
    evolution_stages: List[str] = []
    
    notes: Optional[str] = None

class GroundTruthAnnotationCreate(GroundTruthAnnotationBase):
    pass

class GroundTruthAnnotationOut(GroundTruthAnnotationBase):
    id: int
    meeting_id: int
    created_at: datetime.datetime
    class Config:
        from_attributes = True

# --- Human Evaluation ---
class HumanEvaluationCreate(BaseModel):
    evaluator_name: str
    evaluator_id: Optional[str] = "Evaluator_1"
    method_rated: str = "proposed"
    factual_correctness: int = Field(ge=1, le=5)
    completeness: int = Field(ge=1, le=5)
    conciseness: int = Field(ge=1, le=5, default=4)
    action_item_usefulness: int = Field(ge=1, le=5, default=4)
    decision_accuracy: int = Field(ge=1, le=5, default=4)
    evidence_quality: int = Field(ge=1, le=5, default=4)
    overall_usefulness: int = Field(ge=1, le=5, default=4)
    qualitative_feedback: Optional[str] = None

class HumanEvaluationOut(HumanEvaluationCreate):
    id: int
    meeting_id: int
    created_at: datetime.datetime
    class Config:
        from_attributes = True

# --- Experiment Runs ---
class ExperimentRunOut(BaseModel):
    id: int
    meeting_id: int
    experiment_name: str
    configuration_type: str
    llm_provider: str
    model_name: str
    prompt_version: str
    dataset_version: Optional[str] = "v1.0"
    score_weights: Optional[Dict[str, Any]] = None
    latency_seconds: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    
    action_item_precision: Optional[float] = None
    action_item_recall: Optional[float] = None
    action_item_f1: Optional[float] = None
    owner_accuracy: Optional[float] = None
    deadline_accuracy: Optional[float] = None
    
    decision_precision: Optional[float] = None
    decision_recall: Optional[float] = None
    decision_f1: Optional[float] = None
    
    risk_precision: Optional[float] = None
    risk_recall: Optional[float] = None
    risk_f1: Optional[float] = None
    
    conflict_precision: Optional[float] = None
    conflict_recall: Optional[float] = None
    conflict_f1: Optional[float] = None
    conflict_resolution_accuracy: Optional[float] = None
    
    decision_evolution_accuracy: Optional[float] = None
    action_evolution_accuracy: Optional[float] = None
    
    evidence_coverage_rate: Optional[float] = None
    unsupported_claim_rate: Optional[float] = None
    output_brief_json: Optional[Dict[str, Any]] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class PromptVersionOut(BaseModel):
    id: int
    version_code: str
    name: str
    template_text: str
    description: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class ErrorAnalysisCreate(BaseModel):
    experiment_id: Optional[int] = None
    error_type: str
    description: str
    predicted_item: Optional[str] = None
    ground_truth_item: Optional[str] = None
    evidence_text: Optional[str] = None
    notes: Optional[str] = None

class ErrorAnalysisOut(BaseModel):
    id: int
    experiment_id: Optional[int] = None
    meeting_id: int
    error_type: str
    description: str
    predicted_item: Optional[str] = None
    ground_truth_item: Optional[str] = None
    evidence_text: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

# --- Meeting Detail / Summary Out ---
class EvidenceReferenceOut(BaseModel):
    id: int
    claim_id: int
    segment_id: int
    relationship_type: str
    similarity_score: float = 0.0
    speaker_consistency: float = 1.0
    temporal_consistency: float = 1.0
    entity_consistency: float = 1.0
    commitment_strength: float = 1.0
    evidence_score: float = 90.0
    quote_text: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class MeetingClaimOut(BaseModel):
    id: int
    claim_id: str
    meeting_id: int
    claim_type: str
    claim_text: str
    speaker_id: Optional[str] = None
    speaker_name: Optional[str] = None
    timestamp_start: Optional[str] = None
    timestamp_end: Optional[str] = None
    topic_id: Optional[int] = None
    confidence_score: float = 0.85
    confidence_reason: Optional[str] = None
    verification_status: str = "SUPPORTED"
    created_at: datetime.datetime
    evidence_refs: List[EvidenceReferenceOut] = []
    class Config:
        from_attributes = True

class ClaimRelationshipOut(BaseModel):
    id: int
    meeting_id: int
    source_claim_id: str
    target_claim_id: str
    relationship_type: str
    temporal_order: str
    confidence_score: float
    notes: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class ClaimConflictOut(BaseModel):
    id: int
    meeting_id: int
    conflict_type: str
    claim_a_id: Optional[str] = None
    claim_b_id: Optional[str] = None
    description: str
    claim_a_text: Optional[str] = None
    claim_b_text: Optional[str] = None
    evidence_a: Optional[str] = None
    evidence_b: Optional[str] = None
    resolution_status: str
    resolved_value: Optional[str] = None
    resolution_reason: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class DecisionEvolutionOut(BaseModel):
    id: int
    meeting_id: int
    decision_topic: str
    final_decision: str
    status: str
    evolution_stages: List[Dict[str, Any]] = []
    evidence_segment_ids: List[int] = []
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class ActionEvolutionOut(BaseModel):
    id: int
    meeting_id: int
    task_identity: str
    owner: str
    original_deadline: Optional[str] = None
    current_deadline: Optional[str] = None
    status: str
    deadline_history: List[Dict[str, Any]] = []
    owner_history: List[Dict[str, Any]] = []
    evidence_segment_ids: List[int] = []
    notes: Optional[str] = None
    created_at: datetime.datetime
    class Config:
        from_attributes = True

class EvidenceGraphNode(BaseModel):
    id: str
    label: str
    type: str  # "claim" or "segment"
    data: Dict[str, Any]

class EvidenceGraphEdge(BaseModel):
    id: str
    source: str
    target: str
    relationship: str
    score: float = 0.0

class EvidenceGraphOut(BaseModel):
    nodes: List[EvidenceGraphNode] = []
    edges: List[EvidenceGraphEdge] = []
    claims_count: int = 0
    segments_count: int = 0
    relationships_count: int = 0

class VerificationSummaryOut(BaseModel):
    total_claims: int
    supported_count: int
    partially_supported_count: int
    unsupported_count: int
    conflicted_count: int
    unresolved_count: int
    avg_evidence_sufficiency_score: float
    evidence_coverage_rate: float
    unsupported_claim_rate: float
    conflicts: List[ClaimConflictOut] = []

class MeetingOut(BaseModel):
    id: int
    title: str
    date: Optional[str] = None
    duration_seconds: float = 0.0
    original_filename: Optional[str] = None
    file_type: Optional[str] = None
    file_hash: Optional[str] = None
    status: str
    num_speakers: int = 0
    processing_time_seconds: float = 0.0
    processing_telemetry: Dict[str, Any] = {}
    error_message: Optional[str] = None
    executive_summary: Optional[str] = None
    structured_summary: Dict[str, Any] = {}
    summary_grounding_status: str = "GROUNDED"
    suggested_agenda: Optional[str] = None
    baseline_summary: Optional[str] = None
    validation_telemetry: Dict[str, Any] = {}
    evidence_coverage_rate: float = 0.0
    unsupported_claim_rate: float = 0.0
    hallucination_count: int = 0
    total_claims_count: int = 0
    avg_confidence_score: float = 0.0
    is_demo: bool = False
    dataset_tag: str = "User Upload"
    
    # Phase 11 & 13 dataset fields
    domain: str = "Software Project Meeting"
    dataset_split: Optional[str] = None
    ground_truth_status: str = "NOT_ANNOTATED"
    whisper_model: Optional[str] = "tiny"
    whisper_version: Optional[str] = "openai-whisper 20250625"
    privacy_status: str = "LOCAL_PROCESSING"
    is_anonymized: bool = False
    consent_status: str = "CONSENT_CONFIRMED"
    collection_method: str = "DIRECT_RECORDING"
    audio_format: str = "WAV"
    audio_quality_status: str = "GOOD"
    is_complex_case: bool = False
    complex_case_tags: List[str] = []
    dataset_version: Optional[str] = None
    is_frozen_test: bool = False
    frozen_at: Optional[datetime.datetime] = None
    frozen_version: Optional[str] = None
    exclusion_reason: Optional[str] = None
    
    created_at: datetime.datetime
    updated_at: datetime.datetime
    
    participants: List[ParticipantOut] = []
    topics: List[TopicOut] = []
    decisions: List[DecisionOut] = []
    action_items: List[ActionItemOut] = []
    questions: List[QuestionOut] = []
    risks: List[RiskOut] = []
    unresolved_issues: List[UnresolvedIssueOut] = []
    follow_up_items: List[FollowUpItemOut] = []
    claim_verifications: List[ClaimVerificationOut] = []
    claims: List[MeetingClaimOut] = []
    conflicts: List[ClaimConflictOut] = []
    decision_evolutions: List[DecisionEvolutionOut] = []
    action_evolutions: List[ActionEvolutionOut] = []
    ground_truth: List[GroundTruthAnnotationOut] = []
    
    class Config:
        from_attributes = True

# --- Phase 13: Annotation Disagreements ---
class AnnotationDisagreementCreate(BaseModel):
    segment_id: Optional[int] = None
    entity_text: str
    evidence_quote: Optional[str] = None
    annotator_1_id: str = "Annotator_1"
    annotator_1_label: str
    annotator_2_id: str = "Annotator_2"
    annotator_2_label: str
    disagreement_type: str  # DECISION_VS_RECOMMENDATION, OWNER_MISMATCH, DEADLINE_MISMATCH, ENTITY_TYPE_MISMATCH

class AnnotationDisagreementResolve(BaseModel):
    resolved_label: str
    reviewer_id: str
    resolution_notes: Optional[str] = None

class AnnotationDisagreementOut(BaseModel):
    id: int
    meeting_id: int
    segment_id: Optional[int] = None
    entity_text: str
    evidence_quote: Optional[str] = None
    annotator_1_id: str
    annotator_1_label: str
    annotator_2_id: str
    annotator_2_label: str
    disagreement_type: str
    resolution_status: str
    resolved_label: Optional[str] = None
    reviewer_id: Optional[str] = None
    resolution_notes: Optional[str] = None
    created_at: datetime.datetime
    resolved_at: Optional[datetime.datetime] = None

    class Config:
        from_attributes = True

# --- Phase 11 & Phase 13: Dataset Manifest & Quality Report Schemas ---
class DatasetManifestOut(BaseModel):
    total_meetings: int
    real_meetings_count: int
    demo_meetings_count: int
    annotated_meetings_count: int
    verified_ground_truth_count: int
    double_annotated_count: int = 0
    frozen_test_meetings_count: int = 0
    dataset_version: str = "v1.0.0"
    target_progress: Dict[str, Any] = {}
    total_duration_seconds: float
    total_duration_formatted: str
    domain_distribution: Dict[str, int]
    split_distribution: Dict[str, int]
    annotation_status_distribution: Dict[str, int]
    privacy_distribution: Dict[str, int]
    consent_distribution: Dict[str, int] = {}
    audio_quality_distribution: Dict[str, int] = {}
    meetings: List[Dict[str, Any]] = []

class DatasetLeakageReportOut(BaseModel):
    leakage_detected: bool
    overlap_meetings: List[int] = []
    near_duplicate_pairs: List[Dict[str, Any]] = []
    split_integrity: str
    details: str

class AudioQualityReportOut(BaseModel):
    total_audios_analyzed: int
    quality_breakdown: Dict[str, int]
    format_breakdown: Dict[str, int]
    transcription_status_breakdown: Dict[str, int]
    average_processing_time_sec: float
    meetings_audio_quality: List[Dict[str, Any]] = []

class DatasetBalanceReportOut(BaseModel):
    domain_distribution: Dict[str, int]
    duration_buckets: Dict[str, int]
    speaker_count_buckets: Dict[str, int]
    entity_counts: Dict[str, int]
    complex_cases_count: int
    dataset_bias_summary: str

class AnnotationQualityScoreOut(BaseModel):
    evidence_completeness_percent: float
    timestamp_validity_percent: float
    speaker_validity_percent: float
    reviewer_verification_percent: float
    inter_annotator_agreement_score: Optional[str] = None
    disagreements_count: int
    resolved_disagreements_count: int
    overall_quality_tier: str

class DataQualityReportOut(BaseModel):
    total_real_meetings: int
    annotated_meetings: int
    unannotated_meetings: int
    total_annotations_count: int
    verified_annotations_count: int
    incomplete_annotations_count: int
    missing_evidence_count: int
    entity_breakdown: Dict[str, int]
    inter_annotator_agreement: Optional[str] = None
    data_quality_status: str

class DetailedEvaluationMetricsOut(BaseModel):
    meeting_id: int
    has_ground_truth: bool
    ground_truth_status: str
    
    # Decisions
    decision_precision: Optional[float] = None
    decision_recall: Optional[float] = None
    decision_f1: Optional[float] = None
    decision_tp: int = 0
    decision_fp: int = 0
    decision_fn: int = 0
    
    # Action Items
    action_item_precision: Optional[float] = None
    action_item_recall: Optional[float] = None
    action_item_f1: Optional[float] = None
    task_accuracy: Optional[float] = None
    owner_accuracy: Optional[float] = None
    deadline_accuracy: Optional[float] = None
    action_tp: int = 0
    action_fp: int = 0
    action_fn: int = 0
    
    # Risks
    risk_precision: Optional[float] = None
    risk_recall: Optional[float] = None
    risk_f1: Optional[float] = None
    false_positive_risks: int = 0
    
    # Evidence
    evidence_coverage_rate: Optional[float] = None
    unsupported_claim_rate: Optional[float] = None
    supported_claims_count: int = 0
    partially_supported_count: int = 0
    unsupported_claims_count: int = 0
    
    # Conflicts
    conflict_precision: Optional[float] = None
    conflict_recall: Optional[float] = None
    conflict_f1: Optional[float] = None
    conflict_resolution_accuracy: Optional[float] = None
    
    # Evolution
    decision_evolution_accuracy: Optional[float] = None
    action_evolution_accuracy: Optional[float] = None
    
    descriptive_summary: str

# --- Ask the Meeting QA ---
class ChatMessageRequest(BaseModel):
    question: str

class ChatMessageResponse(BaseModel):
    answer: str
    evidence_quote: Optional[str] = None
    evidence_segment_ids: List[int] = []
    timestamp: Optional[str] = None
    confidence_score: float = 0.0
    has_evidence: bool = True
    evolution_context: Optional[str] = None
    conflict_detected: bool = False
