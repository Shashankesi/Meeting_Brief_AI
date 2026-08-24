import React, { useState, useEffect, useRef } from 'react';
import {
  Search,
  Filter,
  User,
  Clock,
  Edit2,
  Check,
  X,
  Shield,
  Sparkles,
  CheckCircle2,
  FileCheck2,
  AlertTriangle,
  HelpCircle,
  Tag
} from 'lucide-react';
import { Meeting, TranscriptSegment } from '../types';
import { api } from '../services/api';

interface TranscriptExplorerProps {
  meeting: Meeting;
  highlightedSegmentIndex: number | null;
  onSpeakerRenamed: (updatedMeeting: Meeting) => void;
}

export const TranscriptExplorer: React.FC<TranscriptExplorerProps> = ({
  meeting,
  highlightedSegmentIndex,
  onSpeakerRenamed,
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSpeaker, setSelectedSpeaker] = useState('ALL');
  const [viewMode, setViewMode] = useState<'clean' | 'original'>('clean');
  const [renamingSpeakerId, setRenamingSpeakerId] = useState<string | null>(null);
  const [newSpeakerName, setNewSpeakerName] = useState('');
  const [isRenamingLoading, setIsRenamingLoading] = useState(false);

  const segmentRefs = useRef<{ [key: number]: HTMLDivElement | null }>({});

  useEffect(() => {
    if (highlightedSegmentIndex !== null && segmentRefs.current[highlightedSegmentIndex]) {
      segmentRefs.current[highlightedSegmentIndex]?.scrollIntoView({
        behavior: 'smooth',
        block: 'center',
      });
    }
  }, [highlightedSegmentIndex]);

  const uniqueSpeakers = Array.from(
    new Set(meeting.participants.map((p) => p.speaker_name))
  );

  const handleStartRename = (speakerId: string, currentName: string) => {
    setRenamingSpeakerId(speakerId);
    setNewSpeakerName(currentName);
  };

  const handleSaveRename = async (speakerId: string) => {
    if (!newSpeakerName.trim()) return;
    try {
      setIsRenamingLoading(true);
      const updated = await api.renameSpeaker(meeting.id, speakerId, newSpeakerName.trim());
      onSpeakerRenamed(updated);
      setRenamingSpeakerId(null);
    } catch (err) {
      alert('Failed to rename speaker');
    } finally {
      setIsRenamingLoading(false);
    }
  };

  // Pre-calculate segment tags
  const segmentTags: { [key: number]: { label: string; color: string; icon: any }[] } = {};
  (meeting.decisions || []).forEach((d) => {
    (d.evidence_segment_ids || []).forEach((sid) => {
      if (!segmentTags[sid]) segmentTags[sid] = [];
      segmentTags[sid].push({
        label: 'Decision',
        color: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
        icon: CheckCircle2,
      });
    });
  });
  (meeting.action_items || []).forEach((a) => {
    (a.evidence_segment_ids || []).forEach((sid) => {
      if (!segmentTags[sid]) segmentTags[sid] = [];
      segmentTags[sid].push({
        label: 'Action Item',
        color: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
        icon: FileCheck2,
      });
    });
  });
  (meeting.risks || []).forEach((r) => {
    (r.evidence_segment_ids || []).forEach((sid) => {
      if (!segmentTags[sid]) segmentTags[sid] = [];
      segmentTags[sid].push({
        label: 'Risk',
        color: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
        icon: AlertTriangle,
      });
    });
  });
  (meeting.unresolved_issues || []).forEach((u) => {
    (u.evidence_segment_ids || []).forEach((sid) => {
      if (!segmentTags[sid]) segmentTags[sid] = [];
      segmentTags[sid].push({
        label: 'Unresolved',
        color: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
        icon: HelpCircle,
      });
    });
  });

  const filteredSegments = (meeting.segments || []).filter((s) => {
    const matchesSpeaker =
      selectedSpeaker === 'ALL' ||
      s.speaker_name.toLowerCase() === selectedSpeaker.toLowerCase() ||
      s.speaker_id.toLowerCase() === selectedSpeaker.toLowerCase();

    const matchesSearch =
      searchQuery === '' ||
      s.clean_text.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.original_text.toLowerCase().includes(searchQuery.toLowerCase()) ||
      s.speaker_name.toLowerCase().includes(searchQuery.toLowerCase());

    return matchesSpeaker && matchesSearch;
  });

  return (
    <div className="space-y-6 pb-12">
      {/* Search & Filter Header Bar */}
      <div className="glass-panel rounded-2xl p-6">
        <div className="flex flex-col md:flex-row gap-4 items-stretch md:items-center justify-between">
          {/* Search Input */}
          <div className="relative flex-1">
            <Search className="w-4 h-4 absolute left-3.5 top-3 text-slate-400" />
            <input
              type="text"
              placeholder="Search transcript, keywords, decisions, action items..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl pl-10 pr-4 py-2 text-sm text-slate-200 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
            />
          </div>

          {/* Speaker Filter & View Mode Toggle */}
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center space-x-2 bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-1.5">
              <Filter className="w-3.5 h-3.5 text-slate-400" />
              <select
                aria-label="Filter by speaker"
                value={selectedSpeaker}
                onChange={(e) => setSelectedSpeaker(e.target.value)}
                className="bg-transparent text-xs text-slate-200 focus:outline-none cursor-pointer"
              >
                <option value="ALL" className="bg-slate-900">All Speakers ({meeting.participants.length})</option>
                {uniqueSpeakers.map((spk) => (
                  <option key={spk} value={spk} className="bg-slate-900">
                    {spk}
                  </option>
                ))}
              </select>
            </div>

            {/* Clean vs Original View Switch */}
            <div className="flex rounded-xl bg-slate-900 border border-slate-700/80 p-0.5 text-xs">
              <button
                onClick={() => setViewMode('clean')}
                className={`px-3 py-1.5 rounded-lg transition font-medium ${
                  viewMode === 'clean'
                    ? 'bg-emerald-500 text-slate-950 shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Clean Transcript
              </button>
              <button
                onClick={() => setViewMode('original')}
                className={`px-3 py-1.5 rounded-lg transition font-medium ${
                  viewMode === 'original'
                    ? 'bg-emerald-500 text-slate-950 shadow'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                Raw Source
              </button>
            </div>
          </div>
        </div>

        {/* Speaker Renaming Bar */}
        <div className="mt-4 pt-4 border-t border-slate-800/80 flex flex-wrap items-center gap-2">
          <span className="text-xs text-slate-400 font-semibold flex items-center gap-1 mr-1">
            <User className="w-3 h-3 text-slate-400" />
            Rename Speakers:
          </span>
          {meeting.participants.map((p) => {
            const isEditing = renamingSpeakerId === p.speaker_id;
            return (
              <div
                key={p.speaker_id}
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs bg-slate-900 border border-slate-700 text-slate-300"
              >
                {isEditing ? (
                  <div className="flex items-center gap-1">
                    <input
                      type="text"
                      value={newSpeakerName}
                      onChange={(e) => setNewSpeakerName(e.target.value)}
                      className="bg-slate-950 border border-emerald-500/50 rounded px-1.5 py-0.5 text-xs text-slate-200 w-32 focus:outline-none"
                      autoFocus
                    />
                    <button
                      onClick={() => handleSaveRename(p.speaker_id)}
                      disabled={isRenamingLoading}
                      className="p-1 hover:text-emerald-400 text-slate-400"
                      title="Save"
                    >
                      <Check className="w-3 h-3 text-emerald-400" />
                    </button>
                    <button
                      onClick={() => setRenamingSpeakerId(null)}
                      className="p-1 hover:text-rose-400 text-slate-400"
                      title="Cancel"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                ) : (
                  <>
                    <span>{p.speaker_name}</span>
                    <button
                      onClick={() => handleStartRename(p.speaker_id, p.speaker_name)}
                      className="p-0.5 hover:text-emerald-400 text-slate-400"
                      title="Rename this speaker across all records"
                    >
                      <Edit2 className="w-3 h-3" />
                    </button>
                  </>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Transcript Utterances List */}
      <div className="space-y-3">
        {filteredSegments.length === 0 ? (
          <div className="glass-panel rounded-2xl p-12 text-center text-slate-400 text-sm">
            No matching transcript utterances found for your query.
          </div>
        ) : (
          filteredSegments.map((seg) => {
            const isHighlighted = highlightedSegmentIndex === seg.segment_index;
            const textToDisplay = viewMode === 'clean' ? seg.clean_text : seg.original_text;
            const tags = segmentTags[seg.segment_index] || [];

            return (
              <div
                key={seg.id || seg.segment_index}
                ref={(el) => {
                  segmentRefs.current[seg.segment_index] = el;
                }}
                className={`p-4 rounded-xl transition-all duration-300 ${
                  isHighlighted
                    ? 'border-2 border-emerald-400 bg-slate-900/95 shadow-lg shadow-emerald-500/20 ring-2 ring-emerald-500/20'
                    : 'glass-panel hover:border-slate-700 bg-slate-900/50'
                }`}
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="font-semibold text-xs sm:text-sm text-emerald-400 flex items-center gap-1">
                      <User className="w-3.5 h-3.5" />
                      {seg.speaker_name}
                    </span>
                    <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-400 font-mono">
                      #{seg.segment_index}
                    </span>
                    {tags.map((tg, tIdx) => {
                      const Icon = tg.icon;
                      return (
                        <span
                          key={tIdx}
                          className={`inline-flex items-center gap-1 text-[10px] font-mono px-2 py-0.5 rounded-full border ${tg.color}`}
                        >
                          <Icon className="w-2.5 h-2.5" />
                          {tg.label}
                        </span>
                      );
                    })}
                  </div>

                  <div className="flex items-center space-x-1.5 text-xs text-slate-400 font-mono">
                    <Clock className="w-3 h-3 text-slate-400" />
                    <span>
                      {seg.timestamp_start} – {seg.timestamp_end}
                    </span>
                  </div>
                </div>

                <p className="text-slate-200 text-xs sm:text-sm leading-relaxed pl-1">
                  {textToDisplay}
                </p>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
};
