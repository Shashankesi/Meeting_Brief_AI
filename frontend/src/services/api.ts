import { Meeting, TranscriptSegment, ChatResponse, GroundTruthAnnotation, HumanEvaluation, ExperimentRun, PromptVersion } from '../types';

const API_BASE = 'http://localhost:8000/api/v1';

export const api = {
  // Meetings
  async listMeetings(mode?: string): Promise<Meeting[]> {
    const url = mode ? `${API_BASE}/meetings?mode=${mode}` : `${API_BASE}/meetings`;
    const res = await fetch(url);
    if (!res.ok) throw new Error('Failed to fetch meetings');
    return res.json();
  },

  async getMeeting(id: number): Promise<Meeting> {
    const res = await fetch(`${API_BASE}/meetings/${id}`);
    if (!res.ok) throw new Error('Failed to fetch meeting details');
    return res.json();
  },

  async getMeetingSegments(id: number): Promise<TranscriptSegment[]> {
    const res = await fetch(`${API_BASE}/meetings/${id}/segments`);
    if (!res.ok) throw new Error('Failed to fetch transcript segments');
    return res.json();
  },

  async uploadMeeting(formData: FormData): Promise<Meeting> {
    const res = await fetch(`${API_BASE}/meetings/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(err.detail || 'Upload failed');
    }
    return res.json();
  },

  async renameSpeaker(meetingId: number, speakerId: string, newName: string): Promise<Meeting> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/rename-speaker`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ speaker_id: speakerId, new_name: newName }),
    });
    if (!res.ok) throw new Error('Failed to rename speaker');
    return res.json();
  },

  async deleteMeeting(meetingId: number): Promise<void> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to delete meeting');
  },

  // Ask the Meeting
  async askMeeting(meetingId: number, question: string): Promise<ChatResponse> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error('Failed to query meeting evidence');
    return res.json();
  },

  // Ground Truth Annotations
  async getAnnotations(meetingId: number): Promise<GroundTruthAnnotation[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/annotations`);
    if (!res.ok) throw new Error('Failed to fetch annotations');
    return res.json();
  },

  async createAnnotation(meetingId: number, data: Partial<GroundTruthAnnotation>): Promise<GroundTruthAnnotation> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/annotations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to save annotation');
    return res.json();
  },

  async deleteAnnotation(meetingId: number, annotationId: number): Promise<void> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/annotations/${annotationId}`, {
      method: 'DELETE',
    });
    if (!res.ok) throw new Error('Failed to delete annotation');
  },

  // Human Evaluation
  async getEvaluations(meetingId: number): Promise<HumanEvaluation[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/evaluations`);
    if (!res.ok) throw new Error('Failed to fetch evaluations');
    return res.json();
  },

  async submitEvaluation(meetingId: number, data: Partial<HumanEvaluation>): Promise<HumanEvaluation> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/evaluations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to submit evaluation');
    return res.json();
  },

  async getEvaluationStats(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/evaluations/summary`);
    if (!res.ok) throw new Error('Failed to fetch evaluation stats');
    return res.json();
  },

  // Experiments & Ablation
  async getExperiments(meetingId: number): Promise<ExperimentRun[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments`);
    if (!res.ok) throw new Error('Failed to fetch experiments');
    return res.json();
  },

  async runAblation(meetingId: number, ablationType: string, provider: string = 'offline_heuristic'): Promise<ExperimentRun> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/run-ablation?ablation_type=${ablationType}&llm_provider_name=${provider}`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to run ablation study');
    return res.json();
  },

  async getPromptVersions(meetingId: number): Promise<PromptVersion[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/prompts`);
    if (!res.ok) throw new Error('Failed to fetch prompt versions');
    return res.json();
  },

  // Error Analysis
  async getErrorRecords(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/errors`);
    if (!res.ok) throw new Error('Failed to fetch error records');
    return res.json();
  },

  async createErrorRecord(meetingId: number, data: any): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/errors`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to create error record');
    return res.json();
  },

  async getErrorDistribution(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/errors/distribution`);
    if (!res.ok) throw new Error('Failed to fetch error distribution');
    return res.json();
  },

  // Reports
  getMarkdownReportUrl(meetingId: number): string {
    return `${API_BASE}/meetings/${meetingId}/reports/markdown`;
  },

  getLatexReportUrl(meetingId: number): string {
    return `${API_BASE}/meetings/${meetingId}/reports/latex`;
  },

  getCsvTelemetryUrl(meetingId: number): string {
    return `${API_BASE}/meetings/${meetingId}/reports/csv`;
  },

  // Phase 10: Claim-Evidence-Temporal Verification Graph & Evolution
  async getClaims(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/claims`);
    if (!res.ok) throw new Error('Failed to fetch claims');
    return res.json();
  },

  async getClaim(meetingId: number, claimId: string): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/claims/${claimId}`);
    if (!res.ok) throw new Error('Failed to fetch claim');
    return res.json();
  },

  async getEvidenceGraph(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/evidence-graph`);
    if (!res.ok) throw new Error('Failed to fetch evidence graph');
    return res.json();
  },

  async getClaimRelationships(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/claim-relationships`);
    if (!res.ok) throw new Error('Failed to fetch claim relationships');
    return res.json();
  },

  async getConflicts(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/conflicts`);
    if (!res.ok) throw new Error('Failed to fetch conflicts');
    return res.json();
  },

  async getDecisionEvolution(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/decision-evolution`);
    if (!res.ok) throw new Error('Failed to fetch decision evolution');
    return res.json();
  },

  async getActionEvolution(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/action-evolution`);
    if (!res.ok) throw new Error('Failed to fetch action evolution');
    return res.json();
  },

  async getVerificationSummary(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/verification-summary`);
    if (!res.ok) throw new Error('Failed to fetch verification summary');
    return res.json();
  },

  async getPatentDoc(meetingId: number): Promise<string> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/reports/patent-doc`);
    if (!res.ok) throw new Error('Failed to fetch patent documentation');
    return res.text();
  },

  // Phase 11: Dataset, Ground Truth, and Scientific Benchmark APIs
  async verifyAllAnnotations(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/annotations/verify-all`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to verify annotations');
    return res.json();
  },

  async getDatasetManifest(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/manifest`);
    if (!res.ok) throw new Error('Failed to fetch dataset manifest');
    return res.json();
  },

  async getDataQualityReport(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/quality-report`);
    if (!res.ok) throw new Error('Failed to fetch data quality report');
    return res.json();
  },

  async getDetailedMetrics(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/detailed-metrics/${meetingId}`);
    if (!res.ok) throw new Error('Failed to fetch detailed evaluation metrics');
    return res.json();
  },

  async anonymizeMeeting(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/anonymize/${meetingId}`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to anonymize meeting');
    return res.json();
  },

  getDatasetExportUrl(format: string = 'json', split?: string): string {
    let url = `${API_BASE}/dataset/export?export_format=${format}`;
    if (split) url += `&split=${split}`;
    return url;
  },

  // Phase 13: Benchmark Freeze, Quality, Disagreement & Leakage APIs
  async freezeTestBenchmark(version: string = 'v1.0.0'): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/freeze-test?version=${version}`, { method: 'POST' });
    if (!res.ok) throw new Error('Failed to freeze test benchmark');
    return res.json();
  },

  async getLeakageCheck(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/leakage-check`);
    if (!res.ok) throw new Error('Failed to fetch leakage check report');
    return res.json();
  },

  async getAudioQualityReport(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/audio-quality-report`);
    if (!res.ok) throw new Error('Failed to fetch audio quality report');
    return res.json();
  },

  async getDatasetBalanceReport(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/balance-report`);
    if (!res.ok) throw new Error('Failed to fetch dataset balance report');
    return res.json();
  },

  async getAnnotationQualityScore(): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/annotation-quality-score`);
    if (!res.ok) throw new Error('Failed to fetch annotation quality score');
    return res.json();
  },

  async getMeetingDisagreements(meetingId: number): Promise<any[]> {
    const res = await fetch(`${API_BASE}/dataset/disagreements/${meetingId}`);
    if (!res.ok) throw new Error('Failed to fetch disagreements');
    return res.json();
  },

  async recordDisagreement(meetingId: number, data: any): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/disagreements/${meetingId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to record disagreement');
    return res.json();
  },

  async resolveDisagreement(disagreementId: number, data: any): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/disagreements/${disagreementId}/resolve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to resolve disagreement');
    return res.json();
  },

  async getAggregateMetrics(split: string = 'TEST'): Promise<any> {
    const res = await fetch(`${API_BASE}/dataset/aggregate-metrics?split=${split}`);
    if (!res.ok) throw new Error('Failed to fetch aggregate metrics');
    return res.json();
  },

  async getFairnessCheck(meetingId: number, experimentId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/fairness-check/${experimentId}`);
    if (!res.ok) throw new Error('Failed to verify experiment fairness');
    return res.json();
  },

  async getStatisticalAnalysis(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/statistical-analysis`);
    if (!res.ok) throw new Error('Failed to fetch statistical analysis');
    return res.json();
  },

  async getCaseStudySuite(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/case-study-suite`);
    if (!res.ok) throw new Error('Failed to fetch case study suite');
    return res.json();
  },

  async getPaperFigureData(meetingId: number): Promise<any> {
    const res = await fetch(`${API_BASE}/meetings/${meetingId}/experiments/figure-data`);
    if (!res.ok) throw new Error('Failed to fetch paper figure data');
    return res.json();
  },

  getBenchmarkExportUrl(format: string = 'json'): string {
    return `${API_BASE}/dataset/export-benchmark?export_format=${format}`;
  }
};



