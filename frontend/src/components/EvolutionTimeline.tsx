import React, { useState, useEffect } from 'react';
import { Meeting, DecisionEvolution, ActionEvolution } from '../types';
import { api } from '../services/api';
import { 
  History, 
  CheckCircle2, 
  AlertCircle, 
  Clock, 
  User, 
  ArrowRight, 
  ChevronRight, 
  GitCommit,
  Calendar,
  AlertTriangle,
  Lightbulb
} from 'lucide-react';

interface EvolutionTimelineProps {
  meeting: Meeting;
  onNavigateToSegment: (segmentIndex: number) => void;
}

export function EvolutionTimeline({ meeting, onNavigateToSegment }: EvolutionTimelineProps) {
  const [decisionEvolutions, setDecisionEvolutions] = useState<DecisionEvolution[]>([]);
  const [actionEvolutions, setActionEvolutions] = useState<ActionEvolution[]>([]);
  const [activeTab, setActiveTab] = useState<'decisions' | 'actions'>('decisions');
  const [loading, setLoading] = useState<boolean>(true);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [decData, actData] = await Promise.all([
        api.getDecisionEvolution(meeting.id),
        api.getActionEvolution(meeting.id)
      ]);
      setDecisionEvolutions(decData);
      setActionEvolutions(actData);
    } catch (err) {
      console.error('Failed to load evolution data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [meeting.id]);

  const getStageBadge = (stage: string) => {
    switch (stage) {
      case 'PROPOSAL':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-500/10 text-blue-400 border border-blue-500/20">Proposal</span>;
      case 'OBJECTION':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20">Objection</span>;
      case 'MODIFICATION':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-500/10 text-purple-400 border border-purple-500/20">Mitigation</span>;
      case 'CONSENSUS':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">Consensus</span>;
      case 'FINAL_DECISION':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">Final Decision</span>;
      default:
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-500/10 text-slate-400 border border-slate-500/20">{stage}</span>;
    }
  };

  return (
    <div className="space-y-6 pb-12">
      {/* Header */}
      <div className="glass-panel p-6 rounded-2xl border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
            <History className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-100">Temporal Evolution Engine</h2>
            <p className="text-xs text-slate-400">Tracking the chronological lifecycle of decisions and action item commitments over time</p>
          </div>
        </div>

        {/* Tab Toggle */}
        <div className="flex p-1 rounded-xl bg-slate-900/80 border border-slate-800 self-start md:self-auto">
          <button
            onClick={() => setActiveTab('decisions')}
            className={`px-4 py-1.5 rounded-lg text-xs font-semibold transition ${
              activeTab === 'decisions'
                ? 'bg-purple-500 text-white shadow-lg shadow-purple-500/25'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Decision Lifecycles ({decisionEvolutions.length})
          </button>
          <button
            onClick={() => setActiveTab('actions')}
            className={`px-4 py-1.5 rounded-lg text-xs font-semibold transition ${
              activeTab === 'actions'
                ? 'bg-purple-500 text-white shadow-lg shadow-purple-500/25'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Action Item Evolution ({actionEvolutions.length})
          </button>
        </div>
      </div>

      {loading ? (
        <div className="glass-panel p-12 rounded-2xl text-center text-xs text-slate-400">
          Loading chronological evolution threads...
        </div>
      ) : activeTab === 'decisions' ? (
        <div className="space-y-6">
          {decisionEvolutions.length === 0 ? (
            <div className="glass-panel p-12 rounded-2xl text-center text-xs text-slate-400">
              No multi-turn decision evolution threads recorded for this meeting.
            </div>
          ) : (
            decisionEvolutions.map((de, idx) => (
              <div key={de.id || idx} className="glass-panel p-6 rounded-2xl border-slate-800 space-y-6">
                {/* Topic & Final Outcome Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
                  <div>
                    <span className="text-[10px] font-mono uppercase tracking-wider text-purple-400 font-semibold">Decision Subject</span>
                    <h3 className="text-base font-bold text-slate-100">{de.decision_topic}</h3>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs px-3 py-1 rounded-full font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5" /> {de.status}
                    </span>
                  </div>
                </div>

                {/* Final Decision Box */}
                <div className="p-4 rounded-xl bg-purple-500/10 border border-purple-500/20 flex items-start gap-3">
                  <CheckCircle2 className="w-5 h-5 text-purple-400 shrink-0 mt-0.5" />
                  <div>
                    <div className="text-xs font-bold text-purple-300">Final Resolved Decision</div>
                    <div className="text-sm font-semibold text-slate-100 pt-0.5">{de.final_decision}</div>
                  </div>
                </div>

                {/* Evolution Stage Flow */}
                <div className="space-y-3">
                  <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Chronological Discussion Flow</h4>
                  <div className="relative pl-6 space-y-4 before:content-[''] before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
                    {de.evolution_stages.map((stage, sIdx) => (
                      <div key={sIdx} className="relative group">
                        <div className="absolute -left-6 top-1.5 w-4 h-4 rounded-full bg-slate-900 border-2 border-purple-500 flex items-center justify-center">
                          <div className="w-1.5 h-1.5 rounded-full bg-purple-400"></div>
                        </div>
                        <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800 group-hover:border-slate-700 transition space-y-2">
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                              {getStageBadge(stage.stage)}
                              <span className="text-xs font-medium text-slate-300 flex items-center gap-1">
                                <User className="w-3 h-3 text-slate-500" /> {stage.speaker}
                              </span>
                            </div>
                            <button
                              onClick={() => onNavigateToSegment(stage.segment_id)}
                              className="text-[11px] font-mono text-purple-400 hover:text-purple-300 flex items-center gap-1"
                            >
                              <Clock className="w-3 h-3" /> {stage.timestamp} <ArrowRight className="w-3 h-3" />
                            </button>
                          </div>
                          <p className="text-xs text-slate-300 italic">"{stage.text}"</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      ) : (
        <div className="space-y-6">
          {actionEvolutions.length === 0 ? (
            <div className="glass-panel p-12 rounded-2xl text-center text-xs text-slate-400">
              No action item evolution records recorded for this meeting.
            </div>
          ) : (
            actionEvolutions.map((ae, idx) => (
              <div key={ae.id || idx} className="glass-panel p-6 rounded-2xl border-slate-800 space-y-5">
                {/* Header */}
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
                  <div>
                    <span className="text-[10px] font-mono uppercase tracking-wider text-purple-400 font-semibold">Action Deliverable</span>
                    <h3 className="text-base font-bold text-slate-100">{ae.task_identity}</h3>
                  </div>
                  <span className={`text-xs px-3 py-1 rounded-full font-bold border flex items-center gap-1.5 ${
                    ae.status === 'Updated'
                      ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                      : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                  }`}>
                    {ae.status === 'Updated' ? <AlertTriangle className="w-3.5 h-3.5" /> : <CheckCircle2 className="w-3.5 h-3.5" />}
                    Status: {ae.status}
                  </span>
                </div>

                {/* Owner & Deadline Comparison Card */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                  <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Assigned Owner</div>
                    <div className="text-sm font-bold text-slate-100 pt-1 flex items-center gap-1.5">
                      <User className="w-4 h-4 text-purple-400" /> {ae.owner}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-slate-900/60 border border-slate-800">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Original Deadline</div>
                    <div className="text-sm font-bold text-slate-300 pt-1 flex items-center gap-1.5 font-mono">
                      <Calendar className="w-4 h-4 text-slate-500" /> {ae.original_deadline || 'Not specified'}
                    </div>
                  </div>
                  <div className="p-3.5 rounded-xl bg-purple-500/10 border border-purple-500/20">
                    <div className="text-[10px] text-purple-300 uppercase font-bold">Current Verified Deadline</div>
                    <div className="text-sm font-extrabold text-purple-300 pt-1 flex items-center gap-1.5 font-mono">
                      <Calendar className="w-4 h-4 text-purple-400" /> {ae.current_deadline || 'Not specified'}
                    </div>
                  </div>
                </div>

                {/* Timeline History */}
                {ae.deadline_history && ae.deadline_history.length > 0 && (
                  <div className="space-y-2.5 pt-2">
                    <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">Commitment Amendment Log</h4>
                    <div className="space-y-2">
                      {ae.deadline_history.map((dh, dIdx) => (
                        <div key={dIdx} className="p-3 rounded-xl bg-slate-900/40 border border-slate-800 flex items-center justify-between text-xs">
                          <div className="flex items-center gap-2.5">
                            <span className="font-mono text-purple-400 font-semibold px-2 py-0.5 rounded bg-purple-500/10 border border-purple-500/20">
                              {dh.deadline}
                            </span>
                            <span className="text-slate-300">{dh.note}</span>
                          </div>
                          <button
                            onClick={() => onNavigateToSegment(dh.segment_id)}
                            className="font-mono text-[11px] text-purple-400 hover:text-purple-300 flex items-center gap-1"
                          >
                            <Clock className="w-3 h-3" /> {dh.timestamp} <ArrowRight className="w-3 h-3" />
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
