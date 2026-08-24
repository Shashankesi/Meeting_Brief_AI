export type MeetingMode = 'user' | 'research' | 'demo';

export interface Participant {
  id: number;
  meeting_id: number;
  speaker_id: string;
  speaker_name: string;
  utterance_count: number;
  speaking_time_seconds: number;
}

export interface TranscriptSegment {
  id: number;
  meeting_id: number;
  segment_index: number;
  speaker_id: string;
  speaker_name: string;
  timestamp_start: string;
  timestamp_end: string;
  seconds_start: number;
  seconds_end: number;
  original_text: string;
  clean_text: string;
  topic_label?: string;
}

export interface Topic {
  id: number;
  meeting_id: number;
  title: string;
  description?: string;
  start_timestamp?: string;
  end_timestamp?: string;
  subtopics: string[];
  segment_indices: number[];
}

export interface Decision {
  id: number;
  meeting_id: number;
  decision: string;
  speaker_id?: string;
  speaker_name?: string;
  timestamp_start?: string;
  timestamp_end?: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  confidence_score: number;
  confidence_reason?: string;
  validation_status?: 'VERIFIED_DECISION' | 'LIKELY_DECISION' | 'NEEDS_REVIEW' | 'REJECTED_DISCUSSION' | 'REJECTED_QUESTION' | 'REJECTED_SUGGESTION' | string;
  validation_score?: number;
  validation_reason?: string;
  context_segment_ids?: number[];
}

export interface ActionItem {
  id: number;
  meeting_id: number;
  task: string;
  owner: string;
  deadline: string;
  priority: 'High' | 'Medium' | 'Low';
  status: 'Pending' | 'In Progress' | 'Completed';
  timestamp_start?: string;
  timestamp_end?: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  confidence_score: number;
  confidence_reason?: string;
  validation_status?: 'VERIFIED_ACTION' | 'LIKELY_ACTION' | 'NEEDS_REVIEW' | 'REJECTED_CONVERSATIONAL' | 'REJECTED_META_COMMENTARY' | 'REJECTED_HYPOTHETICAL' | 'REJECTED_QUESTION' | 'REJECTED_SUGGESTION' | string;
  validation_score?: number;
  validation_reason?: string;
  context_segment_ids?: number[];
}

export interface Question {
  id: number;
  meeting_id: number;
  question: string;
  asked_by?: string;
  is_answered: boolean;
  answer?: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  timestamp?: string;
}

export interface Risk {
  id: number;
  meeting_id: number;
  risk: string;
  impact: 'High' | 'Medium' | 'Low';
  mentioned_by?: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  timestamp?: string;
}

export interface UnresolvedIssue {
  id: number;
  meeting_id: number;
  issue: string;
  discussed_by?: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  timestamp?: string;
}

export interface FollowUpItem {
  id: number;
  meeting_id: number;
  item: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
}

export interface ClaimVerification {
  id: number;
  meeting_id: number;
  claim_text: string;
  category: string;
  support_status: 'Supported' | 'Partially Supported' | 'Unsupported';
  matched_segment_ids: number[];
  matched_quote?: string;
  similarity_score: number;
  verification_notes?: string;
}

export interface Meeting {
  id: number;
  title: string;
  date?: string;
  duration_seconds: number;
  original_filename?: string;
  file_type?: string;
  status: string;
  num_speakers: number;
  processing_time_seconds: number;
  processing_telemetry?: any;
  executive_summary?: string;
  structured_summary?: any;
  summary_grounding_status?: string;
  suggested_agenda?: string;
  baseline_summary?: string;
  validation_telemetry?: any;
  evidence_coverage_rate: number;
  unsupported_claim_rate: number;
  hallucination_count: number;
  total_claims_count: number;
  avg_confidence_score: number;
  is_demo?: boolean;
  dataset_tag?: string;
  domain?: string;
  dataset_split?: string;
  ground_truth_status?: string;
  whisper_model?: string;
  whisper_version?: string;
  privacy_status?: string;
  is_anonymized?: boolean;
  consent_status?: string;
  collection_method?: string;
  audio_format?: string;
  audio_quality_status?: string;
  is_complex_case?: boolean;
  complex_case_tags?: string[];
  dataset_version?: string;
  is_frozen_test?: boolean;
  frozen_at?: string;
  frozen_version?: string;
  exclusion_reason?: string;
  created_at: string;
  updated_at: string;
  participants: Participant[];
  segments: TranscriptSegment[];
  topics: Topic[];
  decisions: Decision[];
  action_items: ActionItem[];
  questions: Question[];
  risks: Risk[];
  unresolved_issues: UnresolvedIssue[];
  follow_up_items: FollowUpItem[];
  claim_verifications: ClaimVerification[];
  claims?: MeetingClaim[];
  conflicts?: ClaimConflict[];
  decision_evolutions?: DecisionEvolution[];
  action_evolutions?: ActionEvolution[];
  experiments?: ExperimentRun[];
  evaluations?: HumanEvaluation[];
  ground_truth?: GroundTruthAnnotation[];
}

export interface EvidenceReference {
  id: number;
  claim_id: number;
  segment_id: number;
  relationship_type: string;
  similarity_score: number;
  speaker_consistency: number;
  temporal_consistency: number;
  entity_consistency: number;
  commitment_strength: number;
  evidence_score: number;
  quote_text?: string;
  created_at: string;
}

export interface MeetingClaim {
  id: number;
  claim_id: string;
  meeting_id: number;
  claim_type: string;
  claim_text: string;
  speaker_id?: string;
  speaker_name?: string;
  timestamp_start?: string;
  timestamp_end?: string;
  topic_id?: number;
  confidence_score: number;
  confidence_reason?: string;
  verification_status: 'SUPPORTED' | 'PARTIALLY_SUPPORTED' | 'UNSUPPORTED' | 'CONFLICTED' | 'UNRESOLVED';
  created_at: string;
  evidence_refs?: EvidenceReference[];
}

export interface ClaimRelationship {
  id: number;
  meeting_id: number;
  source_claim_id: string;
  target_claim_id: string;
  relationship_type: string;
  temporal_order: string;
  confidence_score: number;
  notes?: string;
  created_at: string;
}

export interface ClaimConflict {
  id: number;
  meeting_id: number;
  conflict_type: string;
  claim_a_id?: string;
  claim_b_id?: string;
  description: string;
  claim_a_text?: string;
  claim_b_text?: string;
  evidence_a?: string;
  evidence_b?: string;
  resolution_status: 'RESOLVED' | 'UNRESOLVED';
  resolved_value?: string;
  resolution_reason?: string;
  created_at: string;
}

export interface DecisionEvolution {
  id: number;
  meeting_id: number;
  decision_topic: string;
  final_decision: string;
  status: string;
  evolution_stages: {
    timestamp: string;
    speaker: string;
    stage: string;
    text: string;
    segment_id: number;
  }[];
  evidence_segment_ids: number[];
  created_at: string;
}

export interface ActionEvolution {
  id: number;
  meeting_id: number;
  task_identity: string;
  owner: string;
  original_deadline?: string;
  current_deadline?: string;
  status: string;
  deadline_history: {
    timestamp: string;
    deadline: string;
    speaker: string;
    segment_id: number;
    note: string;
  }[];
  owner_history: {
    timestamp: string;
    owner: string;
    speaker: string;
    segment_id: number;
    note: string;
  }[];
  evidence_segment_ids: number[];
  notes?: string;
  created_at: string;
}

export interface EvidenceGraphData {
  nodes: {
    id: string;
    label: string;
    type: 'claim' | 'segment';
    data: any;
  }[];
  edges: {
    id: string;
    source: string;
    target: string;
    relationship: string;
    score: number;
  }[];
  claims_count: number;
  segments_count: number;
  relationships_count: number;
}

export interface VerificationSummary {
  total_claims: number;
  supported_count: number;
  partially_supported_count: number;
  unsupported_count: number;
  conflicted_count: number;
  unresolved_count: number;
  avg_evidence_sufficiency_score: number;
  evidence_coverage_rate: number;
  unsupported_claim_rate: number;
  conflicts: ClaimConflict[];
}

export interface GroundTruthAnnotation {
  id: number;
  meeting_id: number;
  entity_type: 'decision' | 'action_item' | 'topic' | 'risk' | 'blocker' | 'unresolved_issue' | 'conflict' | string;
  target_text: string;
  owner?: string;
  deadline?: string;
  priority?: string;
  topic?: string;
  timestamp_start?: string;
  timestamp_end?: string;
  segment_ids: number[];
  speaker?: string;
  annotator_id?: string;
  is_verified?: boolean;
  evidence_quote?: string;
  status?: string;
  conflict_type?: string;
  conflict_status?: string;
  original_deadline?: string;
  updated_deadline?: string;
  evolution_stages?: string[];
  notes?: string;
  created_at: string;
}

export interface HumanEvaluation {
  id: number;
  meeting_id: number;
  evaluator_name: string;
  method_rated: string;
  factual_correctness: number;
  completeness: number;
  conciseness: number;
  action_item_usefulness: number;
  decision_accuracy: number;
  evidence_quality: number;
  overall_usefulness: number;
  qualitative_feedback?: string;
  created_at: string;
}

export interface ExperimentRun {
  id: number;
  meeting_id: number;
  experiment_name: string;
  configuration_type: string;
  llm_provider: string;
  model_name: string;
  prompt_version: string;
  latency_seconds: number;
  input_tokens: number;
  output_tokens: number;
  action_item_precision?: number;
  action_item_recall?: number;
  action_item_f1?: number;
  decision_precision?: number;
  decision_recall?: number;
  decision_f1?: number;
  evidence_coverage_rate?: number;
  unsupported_claim_rate?: number;
  output_brief_json?: any;
  created_at: string;
}

export interface PromptVersion {
  id: number;
  version_code: string;
  name: string;
  template_text: string;
  description?: string;
  created_at: string;
}

export interface ErrorAnalysisRecord {
  id: number;
  experiment_id?: number;
  meeting_id: number;
  error_type: string;
  description: string;
  predicted_item?: string;
  ground_truth_item?: string;
  evidence_text?: string;
  notes?: string;
  created_at: string;
}

export interface ChatResponse {
  answer: string;
  evidence_quote?: string;
  evidence_segment_ids: number[];
  timestamp?: string;
  confidence_score: number;
  has_evidence: boolean;
  evolution_context?: string;
  conflict_detected?: boolean;
}
