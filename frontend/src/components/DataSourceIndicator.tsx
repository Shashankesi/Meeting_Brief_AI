import React from 'react';
import { ShieldCheck, Sparkles, Database, FileCheck, Tag } from 'lucide-react';
import { Meeting } from '../types';

interface DataSourceIndicatorProps {
  meeting: Meeting;
  showAllDetails?: boolean;
}

export const DataSourceIndicator: React.FC<DataSourceIndicatorProps> = ({
  meeting,
  showAllDetails = true,
}) => {
  const isDemo = meeting.is_demo || meeting.dataset_tag === 'Demo Dataset';
  const isResearch = !isDemo && (Boolean(meeting.dataset_split) || meeting.dataset_tag === 'Research Benchmark');
  const isUser = !isDemo && !isResearch;

  if (isDemo) {
    return (
      <div className="inline-flex flex-wrap items-center gap-1.5 font-mono text-xs">
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md bg-purple-500/15 border border-purple-500/30 text-purple-300 font-bold tracking-wide">
          <Sparkles className="w-3 h-3 text-purple-400" />
          DEMO DATA
        </span>
        {showAllDetails && (
          <span className="inline-flex items-center px-2 py-0.5 rounded-md bg-slate-800/80 border border-slate-700 text-slate-400">
            Synthetic Showcase
          </span>
        )}
      </div>
    );
  }

  if (isResearch) {
    return (
      <div className="inline-flex flex-wrap items-center gap-1.5 font-mono text-xs">
        <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 font-bold tracking-wide">
          <ShieldCheck className="w-3 h-3 text-emerald-400" />
          RESEARCH BENCHMARK
        </span>
        {meeting.dataset_split && (
          <span className="inline-flex items-center px-2 py-0.5 rounded-md bg-cyan-500/15 border border-cyan-500/30 text-cyan-300 font-semibold">
            {meeting.dataset_split} SET
          </span>
        )}
        {meeting.ground_truth_status === 'VERIFIED' && (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-teal-500/15 border border-teal-500/30 text-teal-300 font-semibold">
            <FileCheck className="w-3 h-3" />
            VERIFIED GROUND TRUTH
          </span>
        )}
      </div>
    );
  }

  return (
    <div className="inline-flex flex-wrap items-center gap-1.5 font-mono text-xs">
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md bg-blue-500/15 border border-blue-500/30 text-blue-300 font-bold tracking-wide">
        <Database className="w-3 h-3 text-blue-400" />
        USER UPLOAD
      </span>
      {showAllDetails && (
        <span className="inline-flex items-center px-2 py-0.5 rounded-md bg-slate-800/80 border border-slate-700 text-slate-300">
          Real Session
        </span>
      )}
    </div>
  );
};
