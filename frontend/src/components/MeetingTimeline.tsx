import React from 'react';
import { Clock, CheckCircle2, FileCheck2, AlertTriangle, Layers, ExternalLink } from 'lucide-react';
import { Meeting } from '../types';

interface MeetingTimelineProps {
  meeting: Meeting;
  onNavigateToSegment: (segmentIndex: number) => void;
}

export const MeetingTimeline: React.FC<MeetingTimelineProps> = ({
  meeting,
  onNavigateToSegment,
}) => {
  // Aggregate all events with timestamps
  const events: Array<{
    type: 'topic' | 'decision' | 'action_item' | 'risk';
    timestamp: string;
    title: string;
    description?: string;
    speaker?: string;
    segmentIndex?: number;
  }> = [];

  meeting.topics.forEach((t) => {
    events.push({
      type: 'topic',
      timestamp: t.start_timestamp || '00:00:00',
      title: `Topic: ${t.title}`,
      description: t.description,
      segmentIndex: t.segment_indices.length > 0 ? t.segment_indices[0] : 0,
    });
  });

  meeting.decisions.forEach((d) => {
    events.push({
      type: 'decision',
      timestamp: d.timestamp_start || '00:00:00',
      title: `Decision: ${d.decision}`,
      speaker: d.speaker_name,
      segmentIndex: d.evidence_segment_ids.length > 0 ? d.evidence_segment_ids[0] : 0,
    });
  });

  meeting.action_items.forEach((a) => {
    events.push({
      type: 'action_item',
      timestamp: a.timestamp_start || '00:00:00',
      title: `Action: ${a.task}`,
      description: `Assigned to ${a.owner} (Deadline: ${a.deadline})`,
      speaker: a.owner,
      segmentIndex: a.evidence_segment_ids.length > 0 ? a.evidence_segment_ids[0] : 0,
    });
  });

  meeting.risks.forEach((r) => {
    events.push({
      type: 'risk',
      timestamp: r.timestamp || '00:00:00',
      title: `Risk: ${r.risk}`,
      description: `Impact: ${r.impact} (by ${r.mentioned_by || 'Team'})`,
      segmentIndex: r.evidence_segment_ids.length > 0 ? r.evidence_segment_ids[0] : 0,
    });
  });

  // Sort events chronologically
  events.sort((a, b) => a.timestamp.localeCompare(b.timestamp));

  const getEventBadge = (type: string) => {
    switch (type) {
      case 'decision':
        return {
          icon: CheckCircle2,
          color: 'text-indigo-400 border-indigo-500/30 bg-indigo-500/10',
          dot: 'bg-indigo-400 ring-indigo-500/30',
        };
      case 'action_item':
        return {
          icon: FileCheck2,
          color: 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10',
          dot: 'bg-emerald-400 ring-emerald-500/30',
        };
      case 'risk':
        return {
          icon: AlertTriangle,
          color: 'text-rose-400 border-rose-500/30 bg-rose-500/10',
          dot: 'bg-rose-400 ring-rose-500/30',
        };
      default:
        return {
          icon: Layers,
          color: 'text-teal-400 border-teal-500/30 bg-teal-500/10',
          dot: 'bg-teal-400 ring-teal-500/30',
        };
    }
  };

  return (
    <div className="space-y-6 pb-12">
      <div className="glass-panel rounded-2xl p-6 sm:p-8">
        <div className="flex items-center space-x-2 text-emerald-400 mb-2">
          <Clock className="w-5 h-5" />
          <h2 className="text-xl font-bold text-slate-100">Interactive Meeting Timeline</h2>
        </div>
        <p className="text-xs sm:text-sm text-slate-400">
          Chronological sequence of topics, consensus points, and task commitments across the session.
          Click any milestone to jump directly to its transcript source.
        </p>

        {/* Timeline Stream */}
        <div className="relative border-l-2 border-slate-800 ml-4 sm:ml-6 mt-8 space-y-8">
          {events.length === 0 ? (
            <p className="text-xs text-slate-400 italic pl-6">No timestamped events found.</p>
          ) : (
            events.map((evt, idx) => {
              const badge = getEventBadge(evt.type);
              const Icon = badge.icon;

              return (
                <div key={idx} className="relative pl-6 sm:pl-8 group">
                  {/* Timeline node dot */}
                  <div
                    className={`absolute -left-[9px] top-1.5 w-4 h-4 rounded-full ring-4 ring-slate-950 transition-all group-hover:scale-125 ${badge.dot}`}
                  />

                  <div className="glass-panel rounded-xl p-4 sm:p-5 hover:border-slate-700 transition">
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-2">
                      <div className="flex items-center space-x-2">
                        <span
                          className={`inline-flex items-center gap-1 text-xs px-2.5 py-0.5 rounded-full border font-mono font-medium ${badge.color}`}
                        >
                          <Icon className="w-3 h-3" />
                          {evt.type.replace('_', ' ').toUpperCase()}
                        </span>
                        <span className="text-xs font-mono text-slate-400 font-semibold">
                          {evt.timestamp}
                        </span>
                      </div>

                      {evt.segmentIndex !== undefined && (
                        <button
                          onClick={() => onNavigateToSegment(evt.segmentIndex!)}
                          className="flex items-center gap-1 text-xs px-2.5 py-1 rounded bg-slate-900 hover:bg-emerald-600 hover:text-slate-950 text-emerald-400 border border-slate-700 font-medium transition self-start sm:self-auto"
                        >
                          <ExternalLink className="w-3 h-3" />
                          Jump to #{evt.segmentIndex}
                        </button>
                      )}
                    </div>

                    <h3 className="text-sm sm:text-base font-semibold text-slate-200">
                      {evt.title}
                    </h3>

                    {evt.description && (
                      <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                        {evt.description}
                      </p>
                    )}

                    {evt.speaker && (
                      <p className="text-xs text-slate-400 mt-1.5 font-medium">
                        Speaker Attribution: <span className="text-slate-300">{evt.speaker}</span>
                      </p>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
};
