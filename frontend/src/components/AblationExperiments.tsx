import React, { useState } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { Cpu, Play, CheckCircle, Clock, Zap, Layers, Sparkles, FileText, AlertCircle } from 'lucide-react';
import { Meeting, ExperimentRun } from '../types';
import { api } from '../services/api';

interface AblationExperimentsProps {
  meeting: Meeting;
}

export const AblationExperiments: React.FC<AblationExperimentsProps> = ({ meeting }) => {
  const [runningAblation, setRunningAblation] = useState<string | null>(null);
  const [runs, setRuns] = useState<ExperimentRun[]>(meeting.experiments || []);
  const [caseStudy, setCaseStudy] = useState<any>(null);
  const [loadingCaseStudy, setLoadingCaseStudy] = useState(false);

  const ablationConfigs = [
    {
      id: 'A0_direct_llm',
      name: 'A0 — Direct LLM Baseline',
      desc: 'Raw unsegmented transcript with a single direct prompt. No preprocessing, speaker tracking, or verification.',
      components: ['Raw Transcript', 'Direct LLM Prompt'],
    },
    {
      id: 'A1_preprocessing',
      name: 'A1 — Preprocessing & Normalization',
      desc: 'Normalized text, whitespace, and conversational filler filtering without speaker boundaries.',
      components: ['Preprocessing', 'Direct LLM Prompt'],
    },
    {
      id: 'A2_speaker_aware',
      name: 'A2 — Speaker-Aware Extraction',
      desc: 'Diarized turns and speaker attribution without citation binding.',
      components: ['Preprocessing', 'Speaker Diarization', 'LLM'],
    },
    {
      id: 'A3_evidence_grounding',
      name: 'A3 — Evidence Grounding',
      desc: 'Transcript citation binding, segment matching, and lexical grounding.',
      components: ['Preprocessing', 'Speaker Diarization', 'Evidence Grounding', 'LLM'],
    },
    {
      id: 'A4a_without_temporal',
      name: 'A4a — Pipeline w/o Temporal Reasoning',
      desc: 'Claim-Evidence graph and static verification, omitting multi-turn decision and action evolution.',
      components: ['Preprocessing', 'Diarization', 'Claim Graph', 'Static Verification'],
    },
    {
      id: 'A4b_with_temporal',
      name: 'A4b / A4 — Full Proposed Pipeline',
      desc: 'All stages: Diarization, Multi-Stage Extraction, Evidence Binding, Decision Evolution, Action Amendment Tracking, and Claim Verification.',
      components: ['Preprocessing', 'Diarization', 'Claim Graph', 'Temporal Evolution', 'Conflict Engine', 'Claim Verification'],
    },
  ];

  const handleRunAblation = async (ablationId: string) => {
    try {
      setRunningAblation(ablationId);
      const res = await api.runAblation(meeting.id, ablationId);
      setRuns((prev) => {
        const filtered = prev.filter((r) => r.configuration_type !== ablationId);
        return [...filtered, res];
      });
    } catch (err) {
      alert('Failed to execute ablation experiment');
    } finally {
      setRunningAblation(null);
    }
  };

  const handleFetchCaseStudy = async () => {
    try {
      setLoadingCaseStudy(true);
      const res = await fetch(`http://localhost:8000/api/v1/meetings/${meeting.id}/experiments/case-study`);
      if (!res.ok) throw new Error('Failed to load case study');
      const data = await res.json();
      setCaseStudy(data);
    } catch (err: any) {
      alert(err.message || 'Failed to fetch case study');
    } finally {
      setLoadingCaseStudy(false);
    }
  };

  return (
    <div className="space-y-8 pb-12">
      {/* Header with Statistical Disclaimer Banner */}
      <div className="glass-panel rounded-2xl p-6 sm:p-8 space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-emerald-400 mb-2">
              <Cpu className="w-5 h-5" />
              <h2 className="text-xl font-bold text-slate-100">Controlled Ablation Study Suite (A0 through A4b)</h2>
            </div>
            <p className="text-xs sm:text-sm text-slate-400 leading-relaxed max-w-3xl">
              Controlled comparative matrix isolating the empirical contribution of each pipeline component under identical meeting data and ground-truth constraints.
            </p>
          </div>

          <button
            onClick={handleFetchCaseStudy}
            disabled={loadingCaseStudy}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold transition shadow-sm"
          >
            <FileText className="w-4 h-4 text-emerald-400" />
            {loadingCaseStudy ? 'Loading...' : 'Generate Case Study'}
          </button>
        </div>

        {/* Statistical Protection Banner */}
        <div className="flex items-start gap-3 bg-amber-950/30 border border-amber-800/50 rounded-xl p-3.5 text-xs text-amber-200">
          <AlertCircle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
          <div>
            <strong className="text-amber-300 font-semibold">Research Validation Disclaimer:</strong> Current results represent a single verified meeting case-study. Metrics are strictly descriptive until the benchmark dataset is expanded across multi-domain sessions. No statistical significance or generalization is claimed.
          </div>
        </div>
      </div>

      {/* Case Study Modal Viewer if open */}
      {caseStudy && (
        <div className="glass-panel rounded-2xl p-6 border border-emerald-500/30 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <FileText className="w-5 h-5 text-emerald-400" />
              Comparative Paper Case Study: {caseStudy.meeting_id} — {caseStudy.title}
            </h3>
            <button
              onClick={() => setCaseStudy(null)}
              className="text-xs text-slate-400 hover:text-slate-200"
            >
              Close
            </button>
          </div>
          <p className="text-xs text-slate-400 font-mono">{caseStudy.case_study_disclaimer}</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-800">
              <span className="font-bold text-slate-300 block mb-2">A0 Baseline Output</span>
              <pre className="text-slate-400 whitespace-pre-wrap font-sans text-xs max-h-48 overflow-y-auto">
                {JSON.stringify(caseStudy.baseline_a0_output, null, 2)}
              </pre>
            </div>
            <div className="bg-slate-900/80 p-4 rounded-xl border border-emerald-800/40">
              <span className="font-bold text-emerald-400 block mb-2">A4 Proposed Verified Output</span>
              <pre className="text-slate-300 whitespace-pre-wrap font-sans text-xs max-h-48 overflow-y-auto">
                {JSON.stringify(caseStudy.proposed_a4_output, null, 2)}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* Interactive Ablation Runner Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {ablationConfigs.map((cfg) => {
          const run = runs.find((r) => r.configuration_type === cfg.id);
          const isRunning = runningAblation === cfg.id;

          return (
            <div
              key={cfg.id}
              className="glass-panel rounded-2xl p-5 flex flex-col justify-between hover:border-slate-700 transition space-y-4"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="px-2 py-0.5 rounded text-xs font-mono font-bold uppercase bg-slate-800 text-emerald-400 border border-slate-700">
                    {cfg.id.replace('_', ' ')}
                  </span>
                  {run && (
                    <span className="flex items-center gap-1 text-xs text-emerald-400 font-medium">
                      <CheckCircle className="w-3.5 h-3.5" />
                      Executed
                    </span>
                  )}
                </div>

                <h3 className="text-sm sm:text-base font-bold text-slate-200">{cfg.name}</h3>
                <p className="text-xs text-slate-400 leading-relaxed">{cfg.desc}</p>

                {/* Active Components Chips */}
                <div className="flex flex-wrap gap-1.5 pt-2">
                  {cfg.components.map((comp, idx) => (
                    <span
                      key={idx}
                      className="px-2 py-0.5 rounded-md text-xs bg-slate-900 border border-slate-800 text-slate-300"
                    >
                      {comp}
                    </span>
                  ))}
                </div>
              </div>

              {/* Execution Results if executed */}
              {run && (
                <div className="grid grid-cols-3 gap-2 bg-slate-900/80 p-2.5 rounded-xl border border-slate-800 text-xs font-mono text-center">
                  <div>
                    <span className="text-slate-400 text-xs block">Dec. F1</span>
                    <span className="font-bold text-emerald-400">{run.decision_f1 ? `${(run.decision_f1 * 100).toFixed(1)}%` : 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 text-xs block">Act. F1</span>
                    <span className="font-bold text-teal-400">{run.action_item_f1 ? `${(run.action_item_f1 * 100).toFixed(1)}%` : 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 text-xs block">Latency</span>
                    <span className="font-bold text-slate-300">{run.latency_seconds}s</span>
                  </div>
                </div>
              )}

              {/* Run Trigger */}
              <button
                onClick={() => handleRunAblation(cfg.id)}
                disabled={isRunning}
                className="w-full py-2 rounded-xl bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 text-xs font-semibold flex items-center justify-center gap-1.5 transition border border-slate-700"
              >
                {isRunning ? (
                  <>
                    <Clock className="w-3.5 h-3.5 animate-spin text-emerald-400" />
                    Executing {cfg.id.split('_')[0]}...
                  </>
                ) : (
                  <>
                    <Play className="w-3.5 h-3.5 text-emerald-400" />
                    Run Ablation Run
                  </>
                )}
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
};
