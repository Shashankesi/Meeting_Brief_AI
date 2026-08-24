import React, { useState, useEffect } from 'react';
import { Star, UserCheck, CheckCircle2, MessageSquare, Send, BarChart2 } from 'lucide-react';
import { Meeting, HumanEvaluation } from '../types';
import { api } from '../services/api';

interface HumanEvaluationStudioProps {
  meeting: Meeting;
}

export const HumanEvaluationStudio: React.FC<HumanEvaluationStudioProps> = ({ meeting }) => {
  const [evaluations, setEvaluations] = useState<HumanEvaluation[]>([]);
  const [evalStats, setEvalStats] = useState<any>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form State
  const [evaluatorName, setEvaluatorName] = useState('');
  const [methodRated, setMethodRated] = useState<'proposed' | 'baseline'>('proposed');
  const [scores, setScores] = useState({
    factual_correctness: 5,
    completeness: 5,
    conciseness: 4,
    action_item_usefulness: 5,
    decision_accuracy: 5,
    evidence_quality: 5,
    overall_usefulness: 5,
  });
  const [feedback, setFeedback] = useState('');

  const criteriaList = [
    { key: 'factual_correctness', label: '1. Factual Correctness', desc: 'Is the extracted brief strictly faithful to what was actually said?' },
    { key: 'completeness', label: '2. Completeness', desc: 'Were all major decisions and deliverables captured without omission?' },
    { key: 'conciseness', label: '3. Conciseness', desc: 'Is the report free from redundant conversational filler?' },
    { key: 'action_item_usefulness', label: '4. Action-Item Usefulness', desc: 'Are task ownerships and deadlines explicit and actionable?' },
    { key: 'decision_accuracy', label: '5. Decision Accuracy', desc: 'Are recorded decisions genuine consensus points rather than ideas?' },
    { key: 'evidence_quality', label: '6. Evidence Traceability', desc: 'Are citation links and timestamp spans accurate and verifiable?' },
    { key: 'overall_usefulness', label: '7. Overall Scientific Utility', desc: 'Overall rating of the generated brief for research & enterprise use.' },
  ] as const;

  const loadData = async () => {
    try {
      const [evals, stats] = await Promise.all([
        api.getEvaluations(meeting.id),
        api.getEvaluationStats(meeting.id),
      ]);
      setEvaluations(evals);
      setEvalStats(stats);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadData();
  }, [meeting.id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!evaluatorName.trim()) {
      alert('Please enter your evaluator name or researcher ID.');
      return;
    }

    try {
      setIsSubmitting(true);
      await api.submitEvaluation(meeting.id, {
        evaluator_name: evaluatorName.trim(),
        method_rated: methodRated,
        ...scores,
        qualitative_feedback: feedback.trim() || undefined,
      });

      setEvaluatorName('');
      setFeedback('');
      await loadData();
      alert('Human evaluation recorded successfully!');
    } catch (err) {
      alert('Failed to submit evaluation.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-8 pb-12">
      {/* Header */}
      <div className="glass-panel rounded-2xl p-6 sm:p-8">
        <div className="flex items-center space-x-2 text-emerald-400 mb-2">
          <UserCheck className="w-5 h-5" />
          <h2 className="text-xl font-bold text-slate-100">Human Evaluation & Qualitative Review</h2>
        </div>
        <p className="text-xs sm:text-sm text-slate-400 leading-relaxed">
          Record double-blind human evaluator scores across 7 standardized criteria on a 1–5 Likert scale.
          Computes statistical means, medians, and variances for paper reporting.
        </p>
      </div>

      {/* Aggregate Statistics Overview */}
      {evalStats && evalStats.has_data && (
        <div className="glass-panel rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4 border-b border-slate-800 pb-3">
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <BarChart2 className="w-4 h-4 text-emerald-400" />
              Aggregate Evaluator Statistics (N = {evalStats.total_evaluators})
            </h3>
            <span className="text-xs text-slate-400 font-mono">1–5 Scale</span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            {Object.entries(evalStats.metrics).map(([key, val]: [string, any]) => (
              <div key={key} className="bg-slate-900/60 p-3.5 rounded-xl border border-slate-800">
                <span className="text-xs text-slate-400 capitalize block mb-1">
                  {key.replace(/_/g, ' ')}
                </span>
                <div className="flex items-baseline gap-2">
                  <span className="text-xl font-bold text-emerald-400">
                    {val.mean} <span className="text-xs text-slate-400 font-normal">/ 5.0</span>
                  </span>
                </div>
                <span className="text-xs text-slate-400 block mt-0.5 font-mono">
                  Med: {val.median} | σ: {val.stddev}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Evaluation Submission Form & Historical Reviews */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Review Form */}
        <div className="lg:col-span-6 glass-panel rounded-2xl p-6">
          <h3 className="text-base font-bold text-slate-100 mb-4 flex items-center gap-2">
            <Star className="w-4 h-4 text-amber-400" />
            Submit Evaluator Score
          </h3>

          <form onSubmit={handleSubmit} className="space-y-5 text-xs sm:text-sm">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Evaluator Name / Identifier *
                </label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Dr. Jane Doe (NLP Evaluator)"
                  value={evaluatorName}
                  onChange={(e) => setEvaluatorName(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                  Methodology Evaluated:
                </label>
                <select
                  aria-label="Methodology Evaluated"
                  value={methodRated}
                  onChange={(e) => setMethodRated(e.target.value as any)}
                  className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none"
                >
                  <option value="proposed">Proposed Evidence-Grounded Pipeline</option>
                  <option value="baseline">Baseline Direct-Prompt Summary</option>
                </select>
              </div>
            </div>

            {/* Criteria 1-5 Star Radios */}
            <div className="space-y-3 pt-2">
              {criteriaList.map((crit) => (
                <div key={crit.key} className="bg-slate-900/60 p-3 rounded-xl border border-slate-800 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-200 text-xs">{crit.label}</span>
                    <div className="flex items-center space-x-1">
                      {[1, 2, 3, 4, 5].map((star) => (
                        <button
                          key={star}
                          type="button"
                          onClick={() => setScores((prev) => ({ ...prev, [crit.key]: star }))}
                          className={`w-6 h-6 rounded-md text-xs font-mono font-bold transition ${
                            scores[crit.key as keyof typeof scores] >= star
                              ? 'bg-amber-400 text-slate-950 shadow-sm'
                              : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                          }`}
                        >
                          {star}
                        </button>
                      ))}
                    </div>
                  </div>
                  <p className="text-xs text-slate-400">{crit.desc}</p>
                </div>
              ))}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Qualitative Researcher Feedback:
              </label>
              <textarea
                rows={3}
                placeholder="Specific comments on citation accuracy, speaker attribution, or factual fidelity..."
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700/80 rounded-xl p-3 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting || !evaluatorName.trim()}
              className="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 text-slate-950 font-bold text-xs sm:text-sm transition flex items-center justify-center gap-1.5 shadow-md shadow-emerald-600/20"
            >
              <Send className="w-4 h-4" />
              <span>{isSubmitting ? 'Recording...' : 'Submit Evaluation'}</span>
            </button>
          </form>
        </div>

        {/* Existing Human Reviews */}
        <div className="lg:col-span-6 space-y-4">
          <h3 className="text-base font-bold text-slate-100">
            Recorded Human Reviews ({evaluations.length})
          </h3>

          {evaluations.length === 0 ? (
            <div className="glass-panel rounded-2xl p-12 text-center text-xs text-slate-400">
              No human evaluation scores recorded yet. Submit the first review using the form.
            </div>
          ) : (
            evaluations.map((ev) => (
              <div key={ev.id} className="glass-panel rounded-xl p-4 sm:p-5 hover:border-slate-700 transition space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div className="w-7 h-7 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center font-bold text-xs">
                      {ev.evaluator_name.charAt(0)}
                    </div>
                    <div>
                      <h4 className="text-xs sm:text-sm font-bold text-slate-200">
                        {ev.evaluator_name}
                      </h4>
                      <span className="text-xs text-slate-400 font-mono capitalize">
                        Method: {ev.method_rated}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-1 bg-amber-400/10 border border-amber-400/30 px-2 py-0.5 rounded-lg text-amber-400 font-mono text-xs font-bold">
                    <Star className="w-3.5 h-3.5 fill-current" />
                    <span>{ev.overall_usefulness} / 5.0</span>
                  </div>
                </div>

                {/* Score breakdown pills */}
                <div className="grid grid-cols-3 gap-1.5 text-xs font-mono text-center">
                  <div className="bg-slate-900 p-1.5 rounded border border-slate-800 text-slate-300">
                    Fact: <strong className="text-emerald-400">{ev.factual_correctness}/5</strong>
                  </div>
                  <div className="bg-slate-900 p-1.5 rounded border border-slate-800 text-slate-300">
                    Evidence: <strong className="text-teal-400">{ev.evidence_quality}/5</strong>
                  </div>
                  <div className="bg-slate-900 p-1.5 rounded border border-slate-800 text-slate-300">
                    Action: <strong className="text-indigo-400">{ev.action_item_usefulness}/5</strong>
                  </div>
                </div>

                {ev.qualitative_feedback && (
                  <p className="text-xs text-slate-300 italic bg-slate-900/40 p-2.5 rounded-lg border border-slate-800/80">
                    "{ev.qualitative_feedback}"
                  </p>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};
