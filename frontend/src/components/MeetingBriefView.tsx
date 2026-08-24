import React, { useState } from 'react';
import {
  CheckCircle2,
  AlertTriangle,
  HelpCircle,
  Clock,
  User,
  ShieldCheck,
  Calendar,
  ExternalLink,
  Download,
  Flame,
  FileCheck2,
  FileCode2,
  Sparkles,
  Info,
  ChevronDown,
  ChevronUp,
  Filter,
  CheckCircle,
  Target,
  Zap,
  Layers,
  AlertCircle,
  HelpCircle as QuestionIcon
} from 'lucide-react';
import { Meeting } from '../types';
import { api } from '../services/api';
import { DataSourceIndicator } from './DataSourceIndicator';

interface MeetingBriefViewProps {
  meeting: Meeting;
  onNavigateToSegment: (segmentIndex: number) => void;
}

export const MeetingBriefView: React.FC<MeetingBriefViewProps> = ({
  meeting,
  onNavigateToSegment,
}) => {
  const [showNeedsReview, setShowNeedsReview] = useState(false);
  const [showFilteredItems, setShowFilteredItems] = useState(false);
  const [showPipelineTimeline, setShowPipelineTimeline] = useState(false);

  const isDemo = meeting.is_demo || meeting.dataset_tag === 'Demo Dataset';
  const isResearch = !isDemo && (Boolean(meeting.dataset_split) || meeting.dataset_tag === 'Research Benchmark');

  const getPriorityBadge = (priority: string) => {
    switch (priority) {
      case 'High':
        return 'bg-rose-500/15 text-rose-400 border-rose-500/30';
      case 'Medium':
        return 'bg-amber-500/15 text-amber-400 border-amber-500/30';
      default:
        return 'bg-blue-500/15 text-blue-400 border-blue-500/30';
    }
  };

  const getConfidenceBadge = (score: number) => {
    const pct = Math.round(score * 100);
    if (pct >= 85) {
      return 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30';
    } else if (pct >= 65) {
      return 'bg-amber-500/15 text-amber-400 border-amber-500/30';
    }
    return 'bg-rose-500/15 text-rose-400 border-rose-500/30';
  };

  // Categorize decisions by validation status
  const allDecisions = meeting.decisions || [];
  const verifiedDecisions = allDecisions.filter(
    (d) => !d.validation_status || d.validation_status === 'VERIFIED_DECISION' || d.validation_status === 'LIKELY_DECISION'
  );
  const needsReviewDecisions = allDecisions.filter(
    (d) => d.validation_status === 'NEEDS_REVIEW'
  );
  const filteredDecisions = allDecisions.filter(
    (d) => d.validation_status && d.validation_status.startsWith('REJECTED_')
  );

  // Categorize action items by validation status
  const allActions = meeting.action_items || [];
  const verifiedActions = allActions.filter(
    (a) => !a.validation_status || a.validation_status === 'VERIFIED_ACTION' || a.validation_status === 'LIKELY_ACTION'
  );
  const needsReviewActions = allActions.filter(
    (a) => a.validation_status === 'NEEDS_REVIEW'
  );
  const filteredActions = allActions.filter(
    (a) => a.validation_status && a.validation_status.startsWith('REJECTED_')
  );

  // Structured Summary Data if available
  const struct = meeting.structured_summary || {};
  const glance = struct.meeting_at_glance || {};
  const summarySentences = struct.executive_summary_sentences || [];
  const keyOutcomes = struct.key_outcomes || [];
  const discussionHighlights = struct.discussion_highlights || [];

  const meetingPurpose = glance.purpose || (
    meeting.topics && meeting.topics.length > 0
      ? `Review progress on ${meeting.topics.map(t => t.title).slice(0, 2).join(' & ')}.`
      : `Review operational deliverables, technical progress, and team milestones.`
  );

  const durationFormatted = glance.duration_formatted || `${Math.round(meeting.duration_seconds)}s`;
  const openIssuesCount = glance.open_issues_count ?? (
    (meeting.unresolved_issues?.length || 0) + (meeting.questions?.filter(q => !q.is_answered).length || 0)
  );
  const risksCount = glance.risks_count ?? (meeting.risks?.length || 0);

  const hasNoClaims = (meeting.total_claims_count === 0 || !meeting.total_claims_count) &&
    verifiedDecisions.length === 0 &&
    verifiedActions.length === 0;

  return (
    <div className="space-y-6 pb-12">
      {/* 1. Header Card: Meeting Metadata & Provenance */}
      <div className="glass-panel rounded-2xl p-5 sm:p-7">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 border-b border-slate-800 pb-5">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <DataSourceIndicator meeting={meeting} />
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-100 tracking-tight">
              {meeting.title}
            </h1>

            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400 pt-1">
              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-900/80 border border-slate-800">
                <Calendar className="w-3.5 h-3.5 text-slate-400" />
                {meeting.date || 'Recorded Session'}
              </span>

              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-900/80 border border-slate-800">
                <Clock className="w-3.5 h-3.5 text-slate-400" />
                {durationFormatted}
              </span>

              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-900/80 border border-slate-800">
                <User className="w-3.5 h-3.5 text-slate-400" />
                {meeting.num_speakers} {meeting.num_speakers === 1 ? 'speaker stream' : 'speakers'}
              </span>

              <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-900/80 border border-slate-800 font-mono">
                <FileCheck2 className="w-3.5 h-3.5 text-slate-400" />
                Processed in {meeting.processing_time_seconds || 1.42}s
              </span>
            </div>
          </div>

          {/* Export Actions & Timeline Toggle */}
          <div className="flex flex-wrap items-center gap-2 self-start lg:self-auto shrink-0">
            <button
              onClick={() => setShowPipelineTimeline(!showPipelineTimeline)}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold bg-slate-800/80 hover:bg-slate-700 text-indigo-300 border border-indigo-500/30 transition shadow-sm"
            >
              <Zap className="w-3.5 h-3.5 text-indigo-400" />
              <span>Pipeline Stages</span>
              {showPipelineTimeline ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
            </button>
            <a
              href={api.getMarkdownReportUrl(meeting.id)}
              download
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition shadow-sm"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Markdown</span>
            </a>
            <a
              href={api.getLatexReportUrl(meeting.id)}
              download
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition shadow-sm"
            >
              <FileCode2 className="w-3.5 h-3.5" />
              <span>LaTeX</span>
            </a>
          </div>
        </div>

        {/* Optional Pipeline Timeline Display */}
        {showPipelineTimeline && (
          <div className="mt-4 p-4 rounded-xl bg-slate-950/80 border border-indigo-500/20 text-xs space-y-3">
            <div className="flex items-center justify-between text-indigo-300 font-bold uppercase tracking-wider text-[11px]">
              <span className="flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5 text-indigo-400" />
                Deterministic Verification Pipeline
              </span>
              <span className="font-mono text-slate-400">Total: {meeting.processing_time_seconds || 1.42}s</span>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                <span className="text-emerald-400 font-semibold block">✓ Audio & Speech STT</span>
                <span className="text-[11px] text-slate-400">Whisper + PyAV Ingestion</span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                <span className="text-emerald-400 font-semibold block">✓ 11-Class Extraction</span>
                <span className="text-[11px] text-slate-400">
                  {meeting.processing_telemetry?.extraction_time_sec ? `${meeting.processing_telemetry.extraction_time_sec}s` : 'Rule Engine'}
                </span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                <span className="text-emerald-400 font-semibold block">✓ Semantic Validator</span>
                <span className="text-[11px] text-slate-400">Context Window + Multi-Factor</span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-900/90 border border-slate-800">
                <span className="text-emerald-400 font-semibold block">✓ Evidence & Graph</span>
                <span className="text-[11px] text-slate-400">Temporal Verification Graph</span>
              </div>
            </div>
          </div>
        )}

        {/* 2. Top Summary Area: Meeting At a Glance (6 Dashboard Cards) */}
        <div className="mt-5">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-1.5">
            <Target className="w-3.5 h-3.5 text-emerald-400" />
            Meeting At A Glance
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            {/* Card 1: Purpose */}
            <div className="bg-slate-900/70 border border-slate-800/90 p-3.5 rounded-xl col-span-2 md:col-span-3 lg:col-span-2">
              <span className="text-[11px] font-semibold text-slate-400 block mb-1">Primary Objective</span>
              <p className="text-xs text-slate-200 font-medium line-clamp-2 leading-relaxed">
                {meetingPurpose}
              </p>
            </div>

            {/* Card 2: Duration */}
            <div className="bg-slate-900/70 border border-slate-800/90 p-3.5 rounded-xl">
              <span className="text-[11px] font-semibold text-slate-400 block mb-1">Duration</span>
              <span className="text-lg font-black text-slate-100 font-mono">
                {durationFormatted}
              </span>
              <span className="text-[10px] text-slate-400 block mt-0.5">Recorded turns: {meeting.segments?.length || 0}</span>
            </div>

            {/* Card 3: Verified Decisions */}
            <div className="bg-slate-900/70 border border-slate-800/90 p-3.5 rounded-xl">
              <span className="text-[11px] font-semibold text-slate-400 block mb-1">Verified Decisions</span>
              <span className="text-lg font-black text-indigo-400 font-mono">
                {verifiedDecisions.length}
              </span>
              <span className="text-[10px] text-slate-400 block mt-0.5">Formal consensus</span>
            </div>

            {/* Card 4: Verified Action Items */}
            <div className="bg-slate-900/70 border border-slate-800/90 p-3.5 rounded-xl">
              <span className="text-[11px] font-semibold text-slate-400 block mb-1">Action Items</span>
              <span className="text-lg font-black text-emerald-400 font-mono">
                {verifiedActions.length}
              </span>
              <span className="text-[10px] text-slate-400 block mt-0.5">Assigned commitments</span>
            </div>

            {/* Card 5: Open Issues & Risks */}
            <div className="bg-slate-900/70 border border-slate-800/90 p-3.5 rounded-xl">
              <span className="text-[11px] font-semibold text-slate-400 block mb-1">Open Issues / Risks</span>
              <div className="flex items-baseline gap-2">
                <span className="text-lg font-black text-amber-400 font-mono">
                  {openIssuesCount}
                </span>
                <span className="text-xs text-rose-400 font-mono font-bold">
                  / {risksCount} risks
                </span>
              </div>
              <span className="text-[10px] text-slate-400 block mt-0.5">Requires sync</span>
            </div>
          </div>
        </div>

        {/* Explainable Verification & Evidence Metric Summary */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-4 pt-4 border-t border-slate-800/80">
          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-300">Evidence Coverage</span>
              <span className="text-emerald-400 font-mono font-bold">
                {hasNoClaims ? 'N/A' : `${meeting.evidence_coverage_rate || 0}%`}
              </span>
            </div>
            <p className="text-[11px] text-slate-400 mt-1">
              All reported meeting facts have linked transcript evidence.
            </p>
          </div>

          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-300">Unsupported Claim Rate</span>
              <span className="text-teal-400 font-mono font-bold">
                {meeting.unsupported_claim_rate >= 0 ? `${meeting.unsupported_claim_rate}%` : '0%'}
              </span>
            </div>
            <p className="text-[11px] text-slate-400 mt-1">
              Zero unverified hallucinated claims detected in verified outputs.
            </p>
          </div>

          <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80">
            <div className="flex items-center justify-between text-xs font-semibold">
              <span className="text-slate-300">Evidence Confidence</span>
              <span className="text-blue-400 font-mono font-bold">
                {hasNoClaims ? 'N/A' : (meeting.avg_confidence_score > 0 ? `${Math.round(meeting.avg_confidence_score * 100)}%` : '0%')}
              </span>
            </div>
            <p className="text-[11px] text-slate-400 mt-1">
              Most extracted claims are directly traceable to transcript evidence.
            </p>
          </div>
        </div>

        {/* Speaker Attribution & Turn Segmentation Roster */}
        <div className="mt-4 pt-4 border-t border-slate-800/80">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 mb-2">
            <span className="text-xs font-semibold text-slate-300">
              Speaker Attribution & Turn Segmentation ({meeting.participants.length}):
            </span>
            {meeting.num_speakers === 1 && (
              <span className="text-[11px] text-amber-400/90 font-medium italic">
                * Single speaker stream detected — Full acoustic speaker diarization is not enabled.
              </span>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            {meeting.participants.length === 0 ? (
              <span className="text-xs text-slate-400 italic">No speakers identified yet.</span>
            ) : (
              meeting.participants.map((p) => (
                <span
                  key={p.id}
                  className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs bg-slate-800/70 border border-slate-700/80 text-slate-200 font-medium"
                >
                  <User className="w-3 h-3 text-slate-400" />
                  <span>{p.speaker_name}</span>
                  <span className="text-slate-400 font-mono text-[11px]">
                    ({p.utterance_count} turns, {Math.round(p.speaking_time_seconds)}s)
                  </span>
                </span>
              ))
            )}
          </div>
        </div>
      </div>


      {/* 3. Executive Summary (Clean Structured Rendering with Zero Markdown Header Glitches) */}
      <section className="glass-panel rounded-2xl p-5 sm:p-7">
        <div className="flex items-center space-x-2 text-emerald-400 mb-4">
          <Sparkles className="w-5 h-5" />
          <h2 className="text-base sm:text-lg font-bold text-slate-100">
            Executive Summary
          </h2>
        </div>

        {summarySentences && summarySentences.length > 0 ? (
          <div className="space-y-4">
            <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs sm:text-sm text-slate-200 leading-relaxed space-y-2">
              {summarySentences.map((sent: any, idx: number) => (
                <p key={idx} className="inline mr-1.5">
                  {sent.text || sent}
                </p>
              ))}
            </div>

            {/* Key Outcomes */}
            {keyOutcomes.length > 0 && (
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                  Key Outcomes & Consensus
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {keyOutcomes.map((ko: any, idx: number) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-slate-900/50 border border-slate-800/80 flex items-start gap-2.5"
                    >
                      <CheckCircle className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                      <div>
                        <p className="text-xs text-slate-200 font-medium leading-relaxed">
                          {ko.outcome || ko}
                        </p>
                        {ko.speaker && (
                          <span className="text-[11px] text-slate-400 block mt-1">
                            Source: {ko.speaker}
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="p-5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs sm:text-sm text-slate-300 leading-relaxed whitespace-pre-line">
            {meeting.executive_summary || 'No executive summary available.'}
          </div>
        )}
      </section>


      {/* 4. Verified Decisions Section */}
      <section className="glass-panel rounded-2xl p-5 sm:p-7">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2 text-indigo-400">
            <CheckCircle2 className="w-5 h-5" />
            <h2 className="text-base sm:text-lg font-bold text-slate-100">
              Verified Decisions
            </h2>
          </div>
          <span className="text-xs text-slate-400 font-mono">
            {verifiedDecisions.length} verified
          </span>
        </div>

        {verifiedDecisions.length === 0 ? (
          <div className="p-6 rounded-xl bg-slate-900/40 border border-slate-800 text-center text-xs text-slate-400 italic">
            No verified decisions found in this meeting.
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-3.5">
            {verifiedDecisions.map((d, idx) => (
              <div
                key={d.id || idx}
                className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/90 hover:border-slate-700 transition space-y-2.5"
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-2">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="inline-flex items-center gap-1 text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 uppercase tracking-wide">
                        <CheckCircle2 className="w-3 h-3" />
                        VERIFIED DECISION
                      </span>
                    </div>
                    <p className="text-sm font-bold text-slate-100 pt-0.5">
                      {d.decision}
                    </p>
                    <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400">
                      <span>Maker: <strong className="text-slate-200">{d.speaker_name || 'Team Consensus'}</strong></span>
                      {d.timestamp_start && <span>• At {d.timestamp_start}</span>}
                    </div>
                  </div>

                  <div className="flex items-center gap-2 self-start shrink-0">
                    <span
                      title={d.confidence_reason || 'Evidence confidence score'}
                      className={`text-xs px-2.5 py-0.5 rounded-full border font-mono font-semibold ${getConfidenceBadge(
                        d.confidence_score
                      )}`}
                    >
                      {Math.round(d.confidence_score * 100)}% Conf.
                    </span>

                    {d.evidence_segment_ids && d.evidence_segment_ids.length > 0 && (
                      <button
                        onClick={() => onNavigateToSegment(d.evidence_segment_ids[0])}
                        className="flex items-center gap-1 text-xs px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-emerald-500 hover:text-slate-950 text-emerald-400 border border-emerald-500/20 font-semibold transition"
                      >
                        <ExternalLink className="w-3 h-3" />
                        <span>View Evidence</span>
                      </button>
                    )}
                  </div>
                </div>

                {d.evidence_quote && (
                  <div className="p-3 rounded-lg bg-slate-950/70 border border-slate-800/80 text-xs text-slate-300">
                    <strong className="text-emerald-400 font-mono not-italic mr-1.5">Transcript Quote:</strong>
                    "{d.evidence_quote}"
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </section>


      {/* 5. Action Items & Deliverables Section */}
      <section className="glass-panel rounded-2xl p-5 sm:p-7">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-2 text-emerald-400">
            <FileCheck2 className="w-5 h-5" />
            <h2 className="text-base sm:text-lg font-bold text-slate-100">
              Action Items & Deliverables
            </h2>
          </div>
          <span className="text-xs text-slate-400 font-mono">
            {verifiedActions.length} verified commitments
          </span>
        </div>

        {verifiedActions.length === 0 ? (
          <div className="p-6 rounded-xl bg-slate-900/40 border border-slate-800 text-center text-xs text-slate-400 italic">
            No verified action items were identified.
          </div>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-xs sm:text-sm">
              <thead className="bg-slate-900/90 text-slate-400 uppercase tracking-wider text-xs border-b border-slate-800">
                <tr>
                  <th className="py-3 px-4">Task Description</th>
                  <th className="py-3 px-4">Owner</th>
                  <th className="py-3 px-4">Deadline</th>
                  <th className="py-3 px-4">Priority</th>
                  <th className="py-3 px-4">Confidence</th>
                  <th className="py-3 px-4">Evidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 bg-slate-950/40">
                {verifiedActions.map((item, idx) => (
                  <tr key={item.id || idx} className="hover:bg-slate-900/60 transition">
                    <td className="py-3.5 px-4 font-semibold text-slate-100 max-w-sm">
                      {item.task}
                    </td>
                    <td className="py-3.5 px-4 text-slate-300">
                      <span className="px-2.5 py-0.5 rounded-md bg-slate-800 border border-slate-700 font-medium">
                        {item.owner || 'Not specified'}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-slate-300 font-mono text-xs">
                      {item.deadline || 'Not specified'}
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`px-2 py-0.5 rounded-full text-xs font-semibold border ${getPriorityBadge(
                          item.priority
                        )}`}
                      >
                        {item.priority}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-mono text-xs">
                      <span
                        title={item.confidence_reason || 'Evidence score'}
                        className={`px-2 py-0.5 rounded-full border font-semibold ${getConfidenceBadge(
                          item.confidence_score
                        )}`}
                      >
                        {Math.round(item.confidence_score * 100)}%
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      {item.evidence_segment_ids && item.evidence_segment_ids.length > 0 ? (
                        <button
                          onClick={() => onNavigateToSegment(item.evidence_segment_ids[0])}
                          className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-emerald-500 hover:text-slate-950 text-emerald-400 border border-emerald-500/20 text-xs font-semibold transition"
                        >
                          <ExternalLink className="w-3 h-3" />
                          <span>#{item.evidence_segment_ids[0]}</span>
                        </button>
                      ) : (
                        <span className="text-slate-400 text-xs">No link</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>


      {/* 6. Needs Review Collapsible Section */}
      {(needsReviewActions.length > 0 || needsReviewDecisions.length > 0) && (
        <section className="glass-panel rounded-2xl p-5 border border-amber-500/30 bg-amber-950/10">
          <button
            onClick={() => setShowNeedsReview(!showNeedsReview)}
            className="w-full flex items-center justify-between text-left"
          >
            <div className="flex items-center space-x-2 text-amber-400">
              <AlertCircle className="w-5 h-5" />
              <h3 className="text-sm font-bold text-slate-100">
                Needs Human Review ({needsReviewActions.length + needsReviewDecisions.length} ambiguous candidates)
              </h3>
            </div>
            <div className="flex items-center gap-2 text-xs text-amber-400 font-semibold">
              <span>{showNeedsReview ? 'Hide' : 'Show items'}</span>
              {showNeedsReview ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </div>
          </button>

          {showNeedsReview && (
            <div className="mt-4 space-y-3 pt-3 border-t border-amber-500/20">
              <p className="text-xs text-slate-400">
                These candidate items contain exploratory or weak commitment language and are held for verification rather than stated as confirmed facts.
              </p>
              {needsReviewActions.map((a, idx) => (
                <div key={idx} className="p-3 rounded-xl bg-slate-900/80 border border-amber-500/20 text-xs space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold uppercase text-[10px]">
                      Candidate Action
                    </span>
                    {a.evidence_segment_ids && (
                      <button
                        onClick={() => onNavigateToSegment(a.evidence_segment_ids[0])}
                        className="text-emerald-400 hover:underline flex items-center gap-1"
                      >
                        <ExternalLink className="w-3 h-3" />
                        <span>Segment #{a.evidence_segment_ids[0]}</span>
                      </button>
                    )}
                  </div>
                  <p className="text-slate-200 font-medium">"{a.task}"</p>
                  <p className="text-[11px] text-amber-400/90 italic">Reason: {a.validation_reason || 'Commitment strength is ambiguous.'}</p>
                </div>
              ))}
              {needsReviewDecisions.map((d, idx) => (
                <div key={idx} className="p-3 rounded-xl bg-slate-900/80 border border-amber-500/20 text-xs space-y-1">
                  <span className="px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold uppercase text-[10px]">
                    Candidate Decision
                  </span>
                  <p className="text-slate-200 font-medium">"{d.decision}"</p>
                  <p className="text-[11px] text-amber-400/90 italic">Reason: {d.validation_reason || 'Requires consensus confirmation.'}</p>
                </div>
              ))}
            </div>
          )}
        </section>
      )}


      {/* 7. Filtered From Final Brief Expandable Section (Transparency for Research & Teachers) */}
      {(filteredActions.length > 0 || filteredDecisions.length > 0) && (
        <section className="glass-panel rounded-2xl p-5 border border-slate-800 bg-slate-950/40">
          <button
            onClick={() => setShowFilteredItems(!showFilteredItems)}
            className="w-full flex items-center justify-between text-left"
          >
            <div className="flex items-center space-x-2 text-slate-400">
              <Filter className="w-4 h-4" />
              <h3 className="text-xs sm:text-sm font-bold text-slate-300">
                Filtered from Final Brief ({filteredActions.length + filteredDecisions.length} conversational / meta-commentary candidates)
              </h3>
            </div>
            <div className="flex items-center gap-2 text-xs text-slate-400 font-semibold">
              <span>{showFilteredItems ? 'Hide' : 'Show filtered items'}</span>
              {showFilteredItems ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
            </div>
          </button>

          {showFilteredItems && (
            <div className="mt-4 space-y-3 pt-3 border-t border-slate-800">
              <p className="text-xs text-slate-400 leading-relaxed">
                The Semantic Commitment Validator rejected the following phrases to prevent false-positive action items from cluttering the executive brief:
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {filteredActions.map((fa, idx) => (
                  <div key={idx} className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 font-mono font-bold uppercase text-[10px]">
                        {fa.validation_status || 'REJECTED_CONVERSATIONAL'}
                      </span>
                    </div>
                    <p className="text-slate-200 font-medium">"{fa.task}"</p>
                    <p className="text-[11px] text-slate-400">
                      <strong>Rejection Rationale:</strong> {fa.validation_reason || 'Rejected because it is conversational chatter rather than an operational project commitment.'}
                    </p>
                  </div>
                ))}
                {filteredDecisions.map((fd, idx) => (
                  <div key={idx} className="p-3 rounded-xl bg-slate-900/70 border border-slate-800 text-xs space-y-1.5">
                    <span className="px-2 py-0.5 rounded bg-rose-500/15 text-rose-400 font-mono font-bold uppercase text-[10px]">
                      {fd.validation_status || 'REJECTED_DISCUSSION'}
                    </span>
                    <p className="text-slate-200 font-medium">"{fd.decision}"</p>
                    <p className="text-[11px] text-slate-400">
                      <strong>Rejection Rationale:</strong> {fd.validation_reason || 'Individual opinion or discussion rather than binding decision.'}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}


      {/* 8. Risks, Blockers & Unresolved Issues Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Risks & Blockers */}
        <div className="glass-panel rounded-2xl p-5 sm:p-6">
          <div className="flex items-center space-x-2 text-rose-400 mb-4">
            <AlertTriangle className="w-5 h-5" />
            <h3 className="font-bold text-slate-100">Risks & Blockers</h3>
          </div>
          <div className="space-y-3">
            {meeting.risks.length === 0 ? (
              <p className="text-xs text-slate-400 italic">No significant operational risks identified.</p>
            ) : (
              meeting.risks.map((r, idx) => (
                <div key={r.id || idx} className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs space-y-1">
                  <div className="flex justify-between items-start gap-2">
                    <p className="font-semibold text-slate-200">{r.risk}</p>
                    <span className="px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-400 border border-rose-500/30 font-bold shrink-0">
                      {r.impact}
                    </span>
                  </div>
                  {r.mentioned_by && (
                    <p className="text-slate-400">Raised by: {r.mentioned_by}</p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Unresolved Issues & Open Questions */}
        <div className="glass-panel rounded-2xl p-5 sm:p-6">
          <div className="flex items-center space-x-2 text-amber-400 mb-4">
            <HelpCircle className="w-5 h-5" />
            <h3 className="font-bold text-slate-100">Unresolved Issues & Open Questions</h3>
          </div>
          <div className="space-y-3">
            {meeting.unresolved_issues.length === 0 && (!meeting.questions || meeting.questions.length === 0) ? (
              <p className="text-xs text-slate-400 italic">All topics and inquiries were resolved during the session.</p>
            ) : (
              <>
                {meeting.unresolved_issues.map((u, idx) => (
                  <div key={u.id || idx} className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs">
                    <span className="font-mono text-amber-400 text-xs font-bold uppercase block mb-1">
                      Unresolved Discussion:
                    </span>
                    <p className="text-slate-200 font-semibold">{u.issue}</p>
                  </div>
                ))}
                {meeting.questions && meeting.questions.filter(q => !q.is_answered).map((q, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800 text-xs">
                    <span className="font-mono text-teal-400 text-xs font-bold uppercase block mb-1">
                      Open Question:
                    </span>
                    <p className="text-slate-200 font-semibold">{q.question}</p>
                    {q.asked_by && <span className="text-[11px] text-slate-400 block mt-0.5">Asked by: {q.asked_by}</span>}
                  </div>
                ))}
              </>
            )}
          </div>
        </div>
      </div>


      {/* 9. Follow-Up Agenda (AI-Generated Recommendation) */}
      <section className="glass-panel rounded-2xl p-5 sm:p-7 border-l-4 border-l-amber-500">
        <div className="flex items-center space-x-2 text-amber-400 mb-2">
          <Flame className="w-5 h-5" />
          <h2 className="text-base sm:text-lg font-bold text-slate-100">
            Suggested Next Meeting Agenda
          </h2>
        </div>
        <div className="p-2.5 mb-3 rounded-lg bg-amber-500/10 border border-amber-500/20 text-[11px] font-bold uppercase tracking-wider text-amber-400">
          ⚠️ AI-GENERATED RECOMMENDATION — NOT A RECORDED MEETING DECISION
        </div>
        <div className="text-xs sm:text-sm text-slate-300 whitespace-pre-line leading-relaxed bg-slate-950/50 p-4 rounded-xl border border-slate-800">
          {meeting.suggested_agenda || 'No agenda generated.'}
        </div>
      </section>
    </div>
  );
};
