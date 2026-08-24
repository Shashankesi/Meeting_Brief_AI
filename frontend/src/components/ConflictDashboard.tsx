import React, { useState, useEffect } from 'react';
import { Meeting, ClaimConflict } from '../types';
import { api } from '../services/api';
import { 
  AlertTriangle, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  User, 
  FileText, 
  Scale, 
  HelpCircle,
  ArrowRight
} from 'lucide-react';

interface ConflictDashboardProps {
  meeting: Meeting;
  onNavigateToSegment?: (segmentIndex: number) => void;
}

export function ConflictDashboard({ meeting, onNavigateToSegment }: ConflictDashboardProps) {
  const [conflicts, setConflicts] = useState<ClaimConflict[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [filter, setFilter] = useState<'all' | 'unresolved' | 'resolved'>('all');

  const fetchData = async () => {
    try {
      setLoading(true);
      const data = await api.getConflicts(meeting.id);
      setConflicts(data);
    } catch (err) {
      console.error('Failed to load conflicts:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [meeting.id]);

  const filteredConflicts = conflicts.filter(c => {
    if (filter === 'unresolved') return c.resolution_status === 'UNRESOLVED';
    if (filter === 'resolved') return c.resolution_status === 'RESOLVED';
    return true;
  });

  const unresolvedCount = conflicts.filter(c => c.resolution_status === 'UNRESOLVED').length;
  const resolvedCount = conflicts.filter(c => c.resolution_status === 'RESOLVED').length;

  return (
    <div className="space-y-6 pb-12">
      {/* Header & Metrics */}
      <div className="glass-panel p-6 rounded-2xl border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-rose-500/10 text-rose-400 border border-rose-500/20">
            <Scale className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-slate-100">Conflict Detection & Resolution Dashboard</h2>
            <p className="text-xs text-slate-400">Explicit tracking of differing opinions, owner conflicts, and deadline discrepancies</p>
          </div>
        </div>

        {/* Status Counters & Filters */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
              filter === 'all'
                ? 'bg-slate-800 text-slate-100 border-slate-700'
                : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:text-slate-300'
            }`}
          >
            All Conflicts ({conflicts.length})
          </button>
          <button
            onClick={() => setFilter('unresolved')}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition flex items-center gap-1.5 ${
              filter === 'unresolved'
                ? 'bg-rose-500/20 text-rose-300 border-rose-500/40'
                : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:text-rose-400'
            }`}
          >
            <AlertTriangle className="w-3.5 h-3.5" /> Unresolved ({unresolvedCount})
          </button>
          <button
            onClick={() => setFilter('resolved')}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition flex items-center gap-1.5 ${
              filter === 'resolved'
                ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40'
                : 'bg-slate-900/60 text-slate-400 border-slate-800 hover:text-emerald-400'
            }`}
          >
            <CheckCircle2 className="w-3.5 h-3.5" /> Resolved ({resolvedCount})
          </button>
        </div>
      </div>

      {loading ? (
        <div className="glass-panel p-12 rounded-2xl text-center text-xs text-slate-400">
          Loading conflict logs...
        </div>
      ) : filteredConflicts.length === 0 ? (
        <div className="glass-panel p-12 rounded-2xl text-center space-y-2 border-slate-800">
          <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto" />
          <h3 className="text-sm font-bold text-slate-200">No {filter !== 'all' ? filter : ''} conflicts detected</h3>
          <p className="text-xs text-slate-400 max-w-sm mx-auto">
            All extracted statements are consistent and substantiated without contradictory owner or deadline assignments.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6">
          {filteredConflicts.map((conf, idx) => (
            <div key={conf.id || idx} className="glass-panel p-6 rounded-2xl border-slate-800 space-y-5">
              {/* Conflict Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-800">
                <div className="flex items-center gap-2.5">
                  <span className="text-xs font-mono uppercase px-2.5 py-1 rounded bg-slate-800 text-slate-300 border border-slate-700 font-semibold">
                    {conf.conflict_type.replace('_', ' ')}
                  </span>
                  <h3 className="text-sm font-bold text-slate-100">{conf.description}</h3>
                </div>
                <div>
                  {conf.resolution_status === 'RESOLVED' ? (
                    <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                      <CheckCircle2 className="w-3.5 h-3.5" /> Resolved
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-rose-500/10 text-rose-400 border border-rose-500/20 animate-pulse">
                      <AlertTriangle className="w-3.5 h-3.5" /> Unresolved Conflict
                    </span>
                  )}
                </div>
              </div>

              {/* Side-by-Side Comparison: Claim A vs Claim B */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Claim A */}
                <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between text-[11px] text-slate-400 font-semibold">
                    <span>Statement / Proposal A</span>
                    <span className="font-mono text-indigo-400">{conf.claim_a_id || 'Initial Turn'}</span>
                  </div>
                  <p className="text-xs font-bold text-slate-200">{conf.claim_a_text}</p>
                  {conf.evidence_a && (
                    <p className="text-xs italic text-slate-400 bg-slate-950/50 p-2.5 rounded-lg border border-slate-800/80">
                      "{conf.evidence_a}"
                    </p>
                  )}
                </div>

                {/* Claim B */}
                <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between text-[11px] text-slate-400 font-semibold">
                    <span>Statement / Proposal B</span>
                    <span className="font-mono text-purple-400">{conf.claim_b_id || 'Subsequent Turn'}</span>
                  </div>
                  <p className="text-xs font-bold text-slate-200">{conf.claim_b_text}</p>
                  {conf.evidence_b && (
                    <p className="text-xs italic text-slate-400 bg-slate-950/50 p-2.5 rounded-lg border border-slate-800/80">
                      "{conf.evidence_b}"
                    </p>
                  )}
                </div>
              </div>

              {/* Resolution Verdict Footer */}
              <div className={`p-4 rounded-xl border flex items-start gap-3 ${
                conf.resolution_status === 'RESOLVED'
                  ? 'bg-emerald-500/5 border-emerald-500/20 text-emerald-300'
                  : 'bg-rose-500/5 border-rose-500/20 text-rose-300'
              }`}>
                {conf.resolution_status === 'RESOLVED' ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
                ) : (
                  <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
                )}
                <div className="space-y-1">
                  <div className="text-xs font-bold">
                    Resolution Status: {conf.resolved_value || conf.resolution_status}
                  </div>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    {conf.resolution_reason || 'No final consensus turn resolved this discrepancy in the meeting transcript.'}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
