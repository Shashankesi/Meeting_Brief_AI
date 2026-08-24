import React, { useState, useEffect } from 'react';
import { Tag, Plus, Trash2, CheckCircle2, ShieldCheck, AlertTriangle, User, Calendar, Clock, ChevronLeft, ChevronRight, CheckSquare, Sparkles } from 'lucide-react';
import { Meeting, GroundTruthAnnotation } from '../types';
import { api } from '../services/api';

interface AnnotationStudioProps {
  meeting: Meeting;
  onAnnotationsUpdated?: () => void;
}

export const AnnotationStudio: React.FC<AnnotationStudioProps> = ({
  meeting,
  onAnnotationsUpdated,
}) => {
  const [annotations, setAnnotations] = useState<GroundTruthAnnotation[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isVerifying, setIsVerifying] = useState(false);
  const [currentSegIndex, setCurrentSegIndex] = useState<number>(0);

  // Form State
  const [entityType, setEntityType] = useState<'decision' | 'action_item' | 'risk' | 'blocker' | 'unresolved_issue' | 'conflict'>('action_item');
  const [targetText, setTargetText] = useState('');
  const [owner, setOwner] = useState('');
  const [deadline, setDeadline] = useState('');
  const [priority, setPriority] = useState('Medium');
  const [speaker, setSpeaker] = useState('');
  const [annotatorId, setAnnotatorId] = useState('Annotator_1');
  const [notes, setNotes] = useState('');
  const [selectedSegmentIdx, setSelectedSegmentIdx] = useState<number | ''>('');
  const [evidenceQuote, setEvidenceQuote] = useState('');
  const [conflictType, setConflictType] = useState('DECISION');
  const [conflictStatus, setConflictStatus] = useState('RESOLVED');

  const segments = meeting.segments || [];

  const loadAnnotations = async () => {
    try {
      setIsLoading(true);
      const data = await api.getAnnotations(meeting.id);
      setAnnotations(data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadAnnotations();
    if (segments.length > 0) {
      setSelectedSegmentIdx(segments[0].segment_index);
      setEvidenceQuote(segments[0].clean_text);
      setSpeaker(segments[0].speaker_name);
      setTargetText(segments[0].clean_text);
    }
  }, [meeting.id]);

  const handleSelectSegment = (idx: number) => {
    const seg = segments.find((s) => s.segment_index === idx);
    if (seg) {
      setSelectedSegmentIdx(idx);
      setEvidenceQuote(seg.clean_text);
      setSpeaker(seg.speaker_name);
      setTargetText(seg.clean_text);
      if (entityType === 'action_item') {
        setOwner(seg.speaker_name);
      }
      const segArrIdx = segments.findIndex(s => s.segment_index === idx);
      if (segArrIdx !== -1) setCurrentSegIndex(segArrIdx);
    }
  };

  const handleNextSegment = () => {
    if (currentSegIndex < segments.length - 1) {
      const nextIdx = currentSegIndex + 1;
      setCurrentSegIndex(nextIdx);
      handleSelectSegment(segments[nextIdx].segment_index);
    }
  };

  const handlePrevSegment = () => {
    if (currentSegIndex > 0) {
      const prevIdx = currentSegIndex - 1;
      setCurrentSegIndex(prevIdx);
      handleSelectSegment(segments[prevIdx].segment_index);
    }
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!targetText.trim()) return;

    if (selectedSegmentIdx === '' && !evidenceQuote.trim()) {
      alert('Quality Control Violation: You must link supporting transcript evidence for ground truth.');
      return;
    }

    try {
      setIsSubmitting(true);
      await api.createAnnotation(meeting.id, {
        entity_type: entityType,
        target_text: targetText.trim(),
        owner: owner.trim() || 'Not specified',
        deadline: deadline.trim() || 'Not specified',
        priority: entityType === 'action_item' ? priority : undefined,
        speaker: speaker.trim() || undefined,
        annotator_id: annotatorId,
        is_verified: true,
        evidence_quote: evidenceQuote.trim(),
        segment_ids: selectedSegmentIdx !== '' ? [Number(selectedSegmentIdx)] : [],
        conflict_type: entityType === 'conflict' ? conflictType : undefined,
        conflict_status: entityType === 'conflict' ? conflictStatus : undefined,
        notes: notes.trim() || undefined,
      } as any);

      setTargetText('');
      setOwner('');
      setDeadline('');
      setNotes('');
      await loadAnnotations();
      if (onAnnotationsUpdated) onAnnotationsUpdated();
    } catch (err: any) {
      alert(err.message || 'Failed to save ground-truth annotation');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleVerifyAll = async () => {
    try {
      setIsVerifying(true);
      await api.verifyAllAnnotations(meeting.id);
      await loadAnnotations();
      if (onAnnotationsUpdated) onAnnotationsUpdated();
      alert('All ground truth annotations marked as VERIFIED!');
    } catch (err: any) {
      alert(err.message || 'Failed to verify annotations');
    } finally {
      setIsVerifying(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this annotation?')) return;
    try {
      await api.deleteAnnotation(meeting.id, id);
      await loadAnnotations();
      if (onAnnotationsUpdated) onAnnotationsUpdated();
    } catch (err) {
      alert('Failed to delete annotation');
    }
  };

  const isGroundTruthVerified = annotations.length > 0 && annotations.every((a: any) => a.is_verified);

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="glass-panel rounded-2xl p-6 sm:p-8">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2 text-emerald-400 mb-2">
              <Tag className="w-5 h-5" />
              <h2 className="text-xl font-bold text-slate-100">Human Ground-Truth Annotation Studio</h2>
            </div>
            <p className="text-xs sm:text-sm text-slate-400 leading-relaxed max-w-3xl">
              Create and verify gold-standard human annotations for decisions, action items, deadlines, owners, and conflicts.
              All annotations require transcript grounding. AI predictions never automatically become ground truth.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <span className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold uppercase tracking-wider border ${
              isGroundTruthVerified
                ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40'
                : 'bg-amber-500/15 text-amber-300 border-amber-500/40'
            }`}>
              {isGroundTruthVerified ? (
                <>
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                  GROUND TRUTH: VERIFIED
                </>
              ) : (
                <>
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  GROUND TRUTH: {annotations.length === 0 ? 'NOT AVAILABLE' : 'INCOMPLETE'}
                </>
              )}
            </span>

            {annotations.length > 0 && (
              <button
                onClick={handleVerifyAll}
                disabled={isVerifying}
                className="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-bold text-xs flex items-center gap-1.5 transition shadow-sm"
              >
                <CheckSquare className="w-4 h-4" />
                {isVerifying ? 'Verifying...' : 'Verify All'}
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Creation Form & List Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Creation Form */}
        <div className="lg:col-span-5 glass-panel rounded-2xl p-6 h-fit space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Plus className="w-4 h-4 text-emerald-400" />
              Add Human Annotation
            </h3>
            <div className="flex items-center gap-1 text-xs text-slate-400">
              <span>Segment</span>
              <span className="font-mono font-bold text-slate-200">{currentSegIndex + 1} / {segments.length || 1}</span>
              <button
                type="button"
                onClick={handlePrevSegment}
                disabled={currentSegIndex <= 0}
                className="p-1 text-slate-300 hover:text-white disabled:opacity-30 rounded hover:bg-slate-800"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={handleNextSegment}
                disabled={currentSegIndex >= segments.length - 1}
                className="p-1 text-slate-300 hover:text-white disabled:opacity-30 rounded hover:bg-slate-800"
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          <form onSubmit={handleCreate} className="space-y-4 text-xs sm:text-sm">
            {/* Quick Segment Autofill */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Transcript Evidence Anchor *
              </label>
              <select
                aria-label="Select segment utterance"
                value={selectedSegmentIdx}
                onChange={(e) => handleSelectSegment(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
              >
                <option value="">-- Select Utterance Segment --</option>
                {segments.map((s) => (
                  <option key={s.segment_index} value={s.segment_index}>
                    #{s.segment_index} [{s.timestamp_start}] {s.speaker_name}: {s.clean_text.substring(0, 45)}...
                  </option>
                ))}
              </select>
            </div>

            {/* Entity Type Selection */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Annotation Category:
              </label>
              <div className="grid grid-cols-3 gap-1.5">
                {(['action_item', 'decision', 'risk', 'blocker', 'unresolved_issue', 'conflict'] as const).map((type) => (
                  <button
                    key={type}
                    type="button"
                    onClick={() => setEntityType(type)}
                    className={`py-1.5 px-2 rounded-lg text-xs font-medium border capitalize transition ${
                      entityType === type
                        ? 'bg-emerald-500/15 text-emerald-400 border-emerald-500/40 font-semibold'
                        : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {type.replace('_', ' ')}
                  </button>
                ))}
              </div>
            </div>

            {/* Target Statement / Ground Truth Text */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Target Ground-Truth Statement *
              </label>
              <textarea
                required
                rows={3}
                placeholder="e.g. Migrate production database cluster to PostgreSQL."
                value={targetText}
                onChange={(e) => setTargetText(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700/80 rounded-xl p-3 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
              />
            </div>

            {/* Action Item specific fields */}
            {entityType === 'action_item' && (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Owner (Exact):
                    </label>
                    <input
                      type="text"
                      placeholder="e.g. Rahul or Not specified"
                      value={owner}
                      onChange={(e) => setOwner(e.target.value)}
                      className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                      Deadline (Exact):
                    </label>
                    <input
                      type="text"
                      placeholder="e.g. Monday or Not specified"
                      value={deadline}
                      onChange={(e) => setDeadline(e.target.value)}
                      className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                    Priority:
                  </label>
                  <select
                    aria-label="Priority"
                    value={priority}
                    onChange={(e) => setPriority(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none"
                  >
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Low">Low</option>
                  </select>
                </div>
              </>
            )}

            {/* Conflict specific fields */}
            {entityType === 'conflict' && (
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                    Conflict Type:
                  </label>
                  <select
                    value={conflictType}
                    onChange={(e) => setConflictType(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none"
                  >
                    <option value="DECISION">DECISION</option>
                    <option value="OWNER">OWNER</option>
                    <option value="DEADLINE">DEADLINE</option>
                    <option value="COMMITMENT">COMMITMENT</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                    Resolution Status:
                  </label>
                  <select
                    value={conflictStatus}
                    onChange={(e) => setConflictStatus(e.target.value)}
                    className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none"
                  >
                    <option value="RESOLVED">RESOLVED</option>
                    <option value="UNRESOLVED">UNRESOLVED</option>
                  </select>
                </div>
              </div>
            )}

            {/* Annotator ID & Speaker */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Speaker:
                </label>
                <input
                  type="text"
                  placeholder="e.g. Elena"
                  value={speaker}
                  onChange={(e) => setSpeaker(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Annotator ID:
                </label>
                <input
                  type="text"
                  placeholder="e.g. Annotator_A"
                  value={annotatorId}
                  onChange={(e) => setAnnotatorId(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>
            </div>

            {/* Notes */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Verification Rationale:
              </label>
              <input
                type="text"
                placeholder="e.g. Explicit consensus reached at 00:10:35"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting || !targetText.trim()}
              className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 text-slate-950 font-bold text-xs sm:text-sm transition shadow-md shadow-emerald-600/20"
            >
              {isSubmitting ? 'Saving Ground Truth...' : 'Save Verified Ground Truth'}
            </button>
          </form>
        </div>

        {/* Existing Annotations List */}
        <div className="lg:col-span-7 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-slate-100">
              Gold-Standard Ground Truth Annotations ({annotations.length})
            </h3>
            <span className="text-xs text-slate-400">
              Evaluating: <strong className="text-slate-300">A0 Baseline vs A4 Proposed</strong>
            </span>
          </div>

          {isLoading ? (
            <div className="glass-panel rounded-2xl p-12 text-center text-xs text-slate-400">
              Loading gold-standard ground truth...
            </div>
          ) : annotations.length === 0 ? (
            <div className="glass-panel rounded-2xl p-12 text-center text-slate-400 text-xs sm:text-sm">
              No ground-truth annotations created yet for this meeting.
              Use the form to create gold-standard labels to enable scientific evaluation.
            </div>
          ) : (
            annotations.map((ann: any) => (
              <div
                key={ann.id}
                className="glass-panel rounded-xl p-4 sm:p-5 hover:border-slate-700 transition"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="space-y-1.5 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded-md text-xs font-mono font-semibold uppercase bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        {ann.entity_type.replace('_', ' ')}
                      </span>
                      {ann.is_verified && (
                        <span className="px-2 py-0.5 rounded text-xs bg-emerald-950 text-emerald-400 border border-emerald-800/60 font-mono">
                          VERIFIED
                        </span>
                      )}
                      {ann.annotator_id && (
                        <span className="px-2 py-0.5 rounded text-xs bg-slate-800 text-slate-300 font-mono">
                          {ann.annotator_id}
                        </span>
                      )}
                    </div>

                    <p className="text-sm font-semibold text-slate-200">
                      {ann.target_text}
                    </p>

                    <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400">
                      {ann.owner && (
                        <span>Owner: <strong className="text-slate-300">{ann.owner}</strong></span>
                      )}
                      {ann.deadline && (
                        <span>Deadline: <strong className="text-slate-300 font-mono">{ann.deadline}</strong></span>
                      )}
                      {ann.speaker && (
                        <span>Speaker: <strong className="text-slate-300">{ann.speaker}</strong></span>
                      )}
                      {ann.evidence_quote && (
                        <span className="text-slate-400 italic">Quote: "{ann.evidence_quote.substring(0, 50)}..."</span>
                      )}
                    </div>

                    {ann.notes && (
                      <p className="text-xs text-slate-400 italic mt-1">
                        Note: {ann.notes}
                      </p>
                    )}
                  </div>

                  <button
                    onClick={() => handleDelete(ann.id)}
                    className="p-1.5 text-slate-400 hover:text-rose-400 hover:bg-rose-500/10 rounded-lg transition"
                    title="Delete annotation"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
