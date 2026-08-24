import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, nullable=False)
    hashed_password = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Meeting(Base):
    __tablename__ = "meetings"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    date = Column(String, nullable=True)
    duration_seconds = Column(Float, default=0.0)
    original_filename = Column(String, nullable=True)
    file_type = Column(String, nullable=True)  # audio, video, txt, docx, pdf, srt
    file_path = Column(String, nullable=True)
    file_hash = Column(String, nullable=True, index=True)
    status = Column(String, default="uploaded")  # uploaded, processing, transcribing, segmented, extracted, completed, failed
    num_speakers = Column(Integer, default=0)
    processing_time_seconds = Column(Float, default=0.0)
    processing_telemetry = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    
    # Generated outputs
    executive_summary = Column(Text, nullable=True)
    structured_summary = Column(JSON, default=dict)
    summary_grounding_status = Column(String, default="GROUNDED")  # GROUNDED, PARTIALLY_GROUNDED, UNSUPPORTED
    suggested_agenda = Column(Text, nullable=True)
    baseline_summary = Column(Text, nullable=True)
    validation_telemetry = Column(JSON, default=dict)
    
    # Quantitative Summary Metrics
    evidence_coverage_rate = Column(Float, default=0.0)
    unsupported_claim_rate = Column(Float, default=0.0)
    hallucination_count = Column(Integer, default=0)
    total_claims_count = Column(Integer, default=0)
    avg_confidence_score = Column(Float, default=0.0)
    
    is_demo = Column(Boolean, default=False)
    dataset_tag = Column(String, default="User Upload")  # "Demo Dataset" or "User Upload"
    
    # Phase 11 & Phase 13: Real Research Dataset & Ground Truth Metadata
    domain = Column(String, default="Software Project Meeting")  # Software Project Meeting, Team Planning, Academic Discussion, Project Review, Client Discussion, Brainstorming, Technical Discussion
    dataset_split = Column(String, default=None, nullable=True)  # "DEVELOPMENT" (20%) or "TEST" (80%) or None for user uploads
    ground_truth_status = Column(String, default="NOT_ANNOTATED")  # "NOT_ANNOTATED", "INCOMPLETE", "VERIFIED"
    whisper_model = Column(String, default="tiny")
    whisper_version = Column(String, default="openai-whisper 20250625")
    privacy_status = Column(String, default="LOCAL_PROCESSING")  # "LOCAL_PROCESSING" or "EXTERNAL_API_PROCESSING"
    is_anonymized = Column(Boolean, default=False)
    
    # Phase 13: Provenance, Audio Quality, Benchmark Freeze & Dataset Versioning
    consent_status = Column(String, default="CONSENT_CONFIRMED")  # "CONSENT_CONFIRMED", "CONSENT_PENDING", "NOT_REQUIRED", "UNKNOWN"
    collection_method = Column(String, default="DIRECT_RECORDING")  # "DIRECT_RECORDING", "CONSENTED_IMPORT", "RESEARCH_CORPUS"
    audio_format = Column(String, default="WAV")  # "MP3", "WAV", "M4A", "MP4", "MKV", "TEXT"
    audio_quality_status = Column(String, default="GOOD")  # "GOOD", "ACCEPTABLE", "POOR", "FAILED"
    is_complex_case = Column(Boolean, default=False)
    complex_case_tags = Column(JSON, default=list)  # ["OVERLAPPING_SPEAKERS", "DECISION_MODIFICATIONS", "DEADLINE_CONFLICTS"]
    dataset_version = Column(String, default="v1.0.0")
    is_frozen_test = Column(Boolean, default=False)
    frozen_at = Column(DateTime, nullable=True)
    frozen_version = Column(String, nullable=True)
    exclusion_reason = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    participants = relationship("Participant", back_populates="meeting", cascade="all, delete-orphan")
    segments = relationship("TranscriptSegment", back_populates="meeting", cascade="all, delete-orphan", order_by="TranscriptSegment.segment_index")
    topics = relationship("Topic", back_populates="meeting", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="meeting", cascade="all, delete-orphan")
    action_items = relationship("ActionItem", back_populates="meeting", cascade="all, delete-orphan")
    questions = relationship("Question", back_populates="meeting", cascade="all, delete-orphan")
    risks = relationship("Risk", back_populates="meeting", cascade="all, delete-orphan")
    unresolved_issues = relationship("UnresolvedIssue", back_populates="meeting", cascade="all, delete-orphan")
    follow_up_items = relationship("FollowUpItem", back_populates="meeting", cascade="all, delete-orphan")
    claim_verifications = relationship("ClaimVerification", back_populates="meeting", cascade="all, delete-orphan")
    ground_truth = relationship("GroundTruthAnnotation", back_populates="meeting", cascade="all, delete-orphan")
    disagreements = relationship("AnnotationDisagreement", back_populates="meeting", cascade="all, delete-orphan")
    evaluations = relationship("HumanEvaluation", back_populates="meeting", cascade="all, delete-orphan")
    experiments = relationship("ExperimentRun", back_populates="meeting", cascade="all, delete-orphan")
    error_records = relationship("ErrorAnalysisRecord", cascade="all, delete-orphan")
    
    # Phase 10: Claim-Evidence-Temporal Verification Graph & Evolution Relationships
    claims = relationship("MeetingClaim", back_populates="meeting", cascade="all, delete-orphan")
    evidence_references = relationship("EvidenceReference", back_populates="meeting", cascade="all, delete-orphan")
    claim_relationships = relationship("ClaimRelationship", back_populates="meeting", cascade="all, delete-orphan")
    conflicts = relationship("ClaimConflict", back_populates="meeting", cascade="all, delete-orphan")
    decision_evolutions = relationship("DecisionEvolution", back_populates="meeting", cascade="all, delete-orphan")
    action_evolutions = relationship("ActionEvolution", back_populates="meeting", cascade="all, delete-orphan")

class Participant(Base):
    __tablename__ = "participants"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    speaker_id = Column(String, nullable=False)  # e.g. "Speaker 1" or "speaker_0"
    speaker_name = Column(String, nullable=False)  # User editable name e.g. "Rahul"
    utterance_count = Column(Integer, default=0)
    speaking_time_seconds = Column(Float, default=0.0)
    
    meeting = relationship("Meeting", back_populates="participants")

class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    segment_index = Column(Integer, nullable=False)
    speaker_id = Column(String, nullable=False)
    speaker_name = Column(String, nullable=False)
    timestamp_start = Column(String, nullable=False)  # e.g. "00:02:15"
    timestamp_end = Column(String, nullable=False)    # e.g. "00:02:30"
    seconds_start = Column(Float, default=0.0)
    seconds_end = Column(Float, default=0.0)
    original_text = Column(Text, nullable=False)
    clean_text = Column(Text, nullable=False)
    topic_label = Column(String, nullable=True)
    
    meeting = relationship("Meeting", back_populates="segments")

class Topic(Base):
    __tablename__ = "topics"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    start_timestamp = Column(String, nullable=True)
    end_timestamp = Column(String, nullable=True)
    subtopics = Column(JSON, default=list)  # list of strings
    segment_indices = Column(JSON, default=list)  # list of int segment indices
    
    meeting = relationship("Meeting", back_populates="topics")

class Decision(Base):
    __tablename__ = "decisions"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    decision = Column(Text, nullable=False)
    speaker_id = Column(String, nullable=True)
    speaker_name = Column(String, nullable=True)
    timestamp_start = Column(String, nullable=True)
    timestamp_end = Column(String, nullable=True)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)  # list of segment indices or IDs
    confidence_score = Column(Float, default=0.85)
    confidence_reason = Column(Text, nullable=True)
    validation_status = Column(String, default="VERIFIED_DECISION")  # VERIFIED_DECISION, LIKELY_DECISION, NEEDS_REVIEW, REJECTED_DISCUSSION, REJECTED_QUESTION, REJECTED_SUGGESTION
    validation_score = Column(Float, default=1.0)
    validation_reason = Column(Text, nullable=True)
    context_segment_ids = Column(JSON, default=list)
    
    meeting = relationship("Meeting", back_populates="decisions")

class ActionItem(Base):
    __tablename__ = "action_items"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    task = Column(Text, nullable=False)
    owner = Column(String, nullable=True)  # "Rahul", "Not specified"
    deadline = Column(String, nullable=True)  # "Friday", "2026-08-25", "Not specified"
    priority = Column(String, default="Medium")  # High, Medium, Low
    status = Column(String, default="Pending")  # Pending, In Progress, Completed
    timestamp_start = Column(String, nullable=True)
    timestamp_end = Column(String, nullable=True)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)
    confidence_score = Column(Float, default=0.90)
    confidence_reason = Column(Text, nullable=True)
    validation_status = Column(String, default="VERIFIED_ACTION")  # VERIFIED_ACTION, LIKELY_ACTION, NEEDS_REVIEW, REJECTED_CONVERSATIONAL, REJECTED_HYPOTHETICAL, REJECTED_QUESTION, REJECTED_SUGGESTION, REJECTED_META_COMMENTARY
    validation_score = Column(Float, default=1.0)
    validation_reason = Column(Text, nullable=True)
    context_segment_ids = Column(JSON, default=list)
    
    meeting = relationship("Meeting", back_populates="action_items")

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    question = Column(Text, nullable=False)
    asked_by = Column(String, nullable=True)
    is_answered = Column(Boolean, default=False)
    answer = Column(Text, nullable=True)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)
    timestamp = Column(String, nullable=True)
    
    meeting = relationship("Meeting", back_populates="questions")

class Risk(Base):
    __tablename__ = "risks"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    risk = Column(Text, nullable=False)
    impact = Column(String, default="Medium")  # High, Medium, Low
    mentioned_by = Column(String, nullable=True)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)
    timestamp = Column(String, nullable=True)
    
    meeting = relationship("Meeting", back_populates="risks")

class UnresolvedIssue(Base):
    __tablename__ = "unresolved_issues"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    issue = Column(Text, nullable=False)
    discussed_by = Column(String, nullable=True)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)
    timestamp = Column(String, nullable=True)
    
    meeting = relationship("Meeting", back_populates="unresolved_issues")

class FollowUpItem(Base):
    __tablename__ = "follow_up_items"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    item = Column(Text, nullable=False)
    evidence_quote = Column(Text, nullable=True)
    evidence_segment_ids = Column(JSON, default=list)
    
    meeting = relationship("Meeting", back_populates="follow_up_items")

class ClaimVerification(Base):
    __tablename__ = "claim_verifications"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    claim_text = Column(Text, nullable=False)
    category = Column(String, nullable=False)  # decision, action_item, summary_claim, risk
    support_status = Column(String, nullable=False)  # Supported, Partially Supported, Unsupported
    matched_segment_ids = Column(JSON, default=list)
    matched_quote = Column(Text, nullable=True)
    similarity_score = Column(Float, default=0.0)
    verification_notes = Column(Text, nullable=True)
    
    meeting = relationship("Meeting", back_populates="claim_verifications")

class GroundTruthAnnotation(Base):
    __tablename__ = "ground_truth_annotations"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    entity_type = Column(String, nullable=False)  # decision, action_item, topic, risk, blocker, unresolved_issue, conflict
    target_text = Column(Text, nullable=False)
    owner = Column(String, nullable=True)
    deadline = Column(String, nullable=True)
    priority = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    timestamp_start = Column(String, nullable=True)
    timestamp_end = Column(String, nullable=True)
    segment_ids = Column(JSON, default=list)
    speaker = Column(String, nullable=True)
    
    # Phase 11 additions
    annotator_id = Column(String, default="Annotator_1")
    is_verified = Column(Boolean, default=False)
    evidence_quote = Column(Text, nullable=True)
    status = Column(String, nullable=True)  # Final Decision, Assigned, Updated, Unresolved
    conflict_type = Column(String, nullable=True)  # DECISION, OWNER, DEADLINE, COMMITMENT, EVIDENCE
    conflict_status = Column(String, nullable=True)  # RESOLVED, UNRESOLVED
    original_deadline = Column(String, nullable=True)
    updated_deadline = Column(String, nullable=True)
    evolution_stages = Column(JSON, default=list)  # list of stages e.g. ["PROPOSAL", "OBJECTION", "MODIFICATION", "FINAL_DECISION"]
    
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    meeting = relationship("Meeting", back_populates="ground_truth")

class AnnotationDisagreement(Base):
    __tablename__ = "annotation_disagreements"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    segment_id = Column(Integer, nullable=True)
    entity_text = Column(Text, nullable=False)
    evidence_quote = Column(Text, nullable=True)
    
    annotator_1_id = Column(String, default="Annotator_1")
    annotator_1_label = Column(String, nullable=False)
    annotator_2_id = Column(String, default="Annotator_2")
    annotator_2_label = Column(String, nullable=False)
    
    disagreement_type = Column(String, nullable=False)  # DECISION_VS_RECOMMENDATION, OWNER_MISMATCH, DEADLINE_MISMATCH, ENTITY_TYPE_MISMATCH, CONFLICT_RESOLUTION_MISMATCH
    resolution_status = Column(String, default="PENDING_REVIEW")  # PENDING_REVIEW, RESOLVED_BY_REVIEWER
    resolved_label = Column(String, nullable=True)
    reviewer_id = Column(String, nullable=True)
    resolution_notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    meeting = relationship("Meeting", back_populates="disagreements")

class HumanEvaluation(Base):
    __tablename__ = "human_evaluations"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    evaluator_name = Column(String, nullable=False)
    evaluator_id = Column(String, default="Evaluator_1")
    method_rated = Column(String, default="proposed")  # baseline, proposed
    factual_correctness = Column(Integer, nullable=False)  # 1 to 5
    completeness = Column(Integer, nullable=False)         # 1 to 5
    conciseness = Column(Integer, nullable=False, default=4) # 1 to 5
    action_item_usefulness = Column(Integer, nullable=False, default=4) # 1 to 5
    decision_accuracy = Column(Integer, nullable=False, default=4)    # 1 to 5
    evidence_quality = Column(Integer, nullable=False, default=4)     # 1 to 5
    overall_usefulness = Column(Integer, nullable=False, default=4)   # 1 to 5
    qualitative_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    meeting = relationship("Meeting", back_populates="evaluations")

class ExperimentRun(Base):
    __tablename__ = "experiment_runs"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    experiment_name = Column(String, nullable=False)
    configuration_type = Column(String, nullable=False)  # baseline, proposed, ablation_A, ablation_B, ablation_C, ablation_D, ablation_E, A0, A1, A2, A3, A4, A4a, A4b
    llm_provider = Column(String, default="offline_heuristic")  # gemini, openai, anthropic, ollama, offline_heuristic
    model_name = Column(String, default="default")
    prompt_version = Column(String, default="v1.0")
    dataset_version = Column(String, default="v1.0")
    score_weights = Column(JSON, nullable=True)
    
    # Performance telemetry
    latency_seconds = Column(Float, default=0.0)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    
    # Quantitative scores against Human Ground Truth
    action_item_precision = Column(Float, nullable=True)
    action_item_recall = Column(Float, nullable=True)
    action_item_f1 = Column(Float, nullable=True)
    owner_accuracy = Column(Float, nullable=True)
    deadline_accuracy = Column(Float, nullable=True)
    
    decision_precision = Column(Float, nullable=True)
    decision_recall = Column(Float, nullable=True)
    decision_f1 = Column(Float, nullable=True)
    
    risk_precision = Column(Float, nullable=True)
    risk_recall = Column(Float, nullable=True)
    risk_f1 = Column(Float, nullable=True)
    
    conflict_precision = Column(Float, nullable=True)
    conflict_recall = Column(Float, nullable=True)
    conflict_f1 = Column(Float, nullable=True)
    conflict_resolution_accuracy = Column(Float, nullable=True)
    
    decision_evolution_accuracy = Column(Float, nullable=True)
    action_evolution_accuracy = Column(Float, nullable=True)
    
    evidence_coverage_rate = Column(Float, nullable=True)
    unsupported_claim_rate = Column(Float, nullable=True)
    
    # Store complete output snapshot
    output_brief_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    meeting = relationship("Meeting", back_populates="experiments")

class PromptVersion(Base):
    __tablename__ = "prompt_versions"
    id = Column(Integer, primary_key=True, index=True)
    version_code = Column(String, unique=True, index=True, nullable=False)  # e.g. "V1_baseline", "V2_structured", "V3_evidence_grounded"
    name = Column(String, nullable=False)
    template_text = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ErrorAnalysisRecord(Base):
    __tablename__ = "error_analysis_records"
    id = Column(Integer, primary_key=True, index=True)
    experiment_id = Column(Integer, ForeignKey("experiment_runs.id"), nullable=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    error_type = Column(String, nullable=False)  # Missing Action Item, Incorrect Owner, Incorrect Deadline, Incorrect Decision, Hallucinated Information, Speaker Attribution Error, Evidence Mismatch, Duplicate Extraction, False Positive Risk, False Positive Decision, Incomplete Summary
    description = Column(Text, nullable=False)
    predicted_item = Column(Text, nullable=True)
    ground_truth_item = Column(Text, nullable=True)
    evidence_text = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="error_records")

# ==============================================================================
# PHASE 10: CLAIM–EVIDENCE–TEMPORAL GRAPH & EVOLUTION MODELS
# ==============================================================================

class MeetingClaim(Base):
    __tablename__ = "meeting_claims"
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, index=True, nullable=False)  # e.g. "claim_001"
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    claim_type = Column(String, nullable=False)  # 11-class taxonomy
    claim_text = Column(Text, nullable=False)
    speaker_id = Column(String, nullable=True)
    speaker_name = Column(String, nullable=True)
    timestamp_start = Column(String, nullable=True)
    timestamp_end = Column(String, nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)
    confidence_score = Column(Float, default=0.85)
    confidence_reason = Column(Text, nullable=True)
    verification_status = Column(String, default="SUPPORTED")  # SUPPORTED, PARTIALLY_SUPPORTED, UNSUPPORTED, CONFLICTED, UNRESOLVED
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="claims")
    evidence_refs = relationship("EvidenceReference", back_populates="claim", cascade="all, delete-orphan")

class EvidenceReference(Base):
    __tablename__ = "evidence_references"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    claim_id = Column(Integer, ForeignKey("meeting_claims.id"), nullable=False)
    segment_id = Column(Integer, nullable=False)  # references segment_index
    relationship_type = Column(String, nullable=False)  # SUPPORTS, CONTRADICTS, MODIFIES, CONFIRMS, RETRACTS, UPDATES, SUPERSEDES, DUPLICATES, REFERS_TO
    similarity_score = Column(Float, default=0.0)
    speaker_consistency = Column(Float, default=1.0)
    temporal_consistency = Column(Float, default=1.0)
    entity_consistency = Column(Float, default=1.0)
    commitment_strength = Column(Float, default=1.0)
    evidence_score = Column(Float, default=90.0)  # Evidence Sufficiency Score (0–100)
    quote_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="evidence_references")
    claim = relationship("MeetingClaim", back_populates="evidence_refs")

class ClaimRelationship(Base):
    __tablename__ = "claim_relationships"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    source_claim_id = Column(String, nullable=False)  # e.g. "claim_001"
    target_claim_id = Column(String, nullable=False)  # e.g. "claim_002"
    relationship_type = Column(String, nullable=False)  # SUPPORTS, CONTRADICTS, MODIFIES, CONFIRMS, RETRACTS, UPDATES, SUPERSEDES, DUPLICATES, REFERS_TO
    temporal_order = Column(String, default="BEFORE")  # BEFORE, AFTER, CONCURRENT
    confidence_score = Column(Float, default=0.90)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="claim_relationships")

class ClaimConflict(Base):
    __tablename__ = "claim_conflicts"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    conflict_type = Column(String, nullable=False)  # DECISION_CONFLICT, OWNER_CONFLICT, DEADLINE_CONFLICT, COMMITMENT_CONFLICT, EVIDENCE_CONFLICT
    claim_a_id = Column(String, nullable=True)
    claim_b_id = Column(String, nullable=True)
    description = Column(Text, nullable=False)
    claim_a_text = Column(Text, nullable=True)
    claim_b_text = Column(Text, nullable=True)
    evidence_a = Column(Text, nullable=True)
    evidence_b = Column(Text, nullable=True)
    resolution_status = Column(String, default="UNRESOLVED")  # RESOLVED, UNRESOLVED
    resolved_value = Column(Text, nullable=True)
    resolution_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="conflicts")

class DecisionEvolution(Base):
    __tablename__ = "decision_evolutions"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    decision_topic = Column(String, nullable=False)
    final_decision = Column(Text, nullable=False)
    status = Column(String, default="FINAL_DECISION")  # FINAL_DECISION, CONSENSUS, PROPOSAL, UNRESOLVED
    evolution_stages = Column(JSON, default=list)  # list of {"timestamp": str, "speaker": str, "stage": "PROPOSAL"|"OBJECTION"|"MODIFICATION"|"CONSENSUS"|"FINAL_DECISION", "text": str, "segment_id": int}
    evidence_segment_ids = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="decision_evolutions")

class ActionEvolution(Base):
    __tablename__ = "action_evolutions"
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    task_identity = Column(String, nullable=False)
    owner = Column(String, nullable=False)  # "Rahul", "Not specified", "Unresolved"
    original_deadline = Column(String, nullable=True)  # "Friday"
    current_deadline = Column(String, nullable=True)   # "Monday"
    status = Column(String, default="Assigned")  # Assigned, Updated, Owner_Conflict, Deadline_Conflict, Unresolved
    deadline_history = Column(JSON, default=list)  # list of {"timestamp": str, "deadline": str, "speaker": str, "segment_id": int, "note": str}
    owner_history = Column(JSON, default=list)     # list of {"timestamp": str, "owner": str, "speaker": str, "segment_id": int, "note": str}
    evidence_segment_ids = Column(JSON, default=list)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="action_evolutions")
