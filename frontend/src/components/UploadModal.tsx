import React, { useState } from 'react';
import {
  Upload,
  X,
  FileText,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  Mic,
  Video,
  FileCode,
  ShieldCheck,
  ArrowRight,
  Cpu,
  Loader2
} from 'lucide-react';
import { api } from '../services/api';
import { Meeting } from '../types';

interface UploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onUploadSuccess: (meeting: Meeting) => void;
}

export const UploadModal: React.FC<UploadModalProps> = ({
  isOpen,
  onClose,
  onUploadSuccess,
}) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [meetingTitle, setMeetingTitle] = useState('');
  const [llmProvider, setLlmProvider] = useState('offline_heuristic');
  const [modelName, setModelName] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [currentStep, setCurrentStep] = useState<number>(1);
  const [activeStageIdx, setActiveStageIdx] = useState<number>(0);
  const [errorMsg, setErrorMsg] = useState('');

  const [isDuplicate, setIsDuplicate] = useState(false);

  if (!isOpen) return null;

  const stages = [
    'Audio / Document Ingestion & Validation',
    'Media Container Decoding & 16kHz Resampling',
    'Whisper Local CPU Speech Recognition',
    'Speaker Attribution & Segment Normalization',
    'Multi-Stage Structured Claim Extraction',
    'Evidence Grounding & Citation Binding',
    'Temporal Evolution & Conflict Verification',
    'Evidence-Grounded Brief Synthesis'
  ];

  const sanitizeTitleForInput = (filename: string) => {
    let clean = filename.replace(/\.[^/.]+$/, '');
    clean = clean.replace(/[\(\[]\s*\d{2,4}[kK](?:bps)?\s*[\)\]]/gi, '');
    clean = clean.replace(/[\(\[]\s*\d{3,4}[pP]\s*[\)\]]/gi, '');
    clean = clean.replace(/[\(\[]\s*(?:official\s+audio|official\s+video|lyrics|hd|4k|1080p|720p)\s*[\)\]]/gi, '');
    clean = clean.replace(/\s*-\s*(?:[A-Za-z0-9\s]+(?:Channel|Podcast|Episode|Official|Media|Recordings|Record))\s*$/gi, '');
    clean = clean.replace(/[_-]+/g, ' ').replace(/\s+/g, ' ').trim();
    clean = clean.replace(/^[\s\-–—:]+|[\s\-–—:]+$/g, '');
    return clean ? clean.charAt(0).toUpperCase() + clean.slice(1) : 'Meeting Session';
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const f = e.target.files[0];
      setSelectedFile(f);
      setIsDuplicate(false);
      setErrorMsg('');
      if (!meetingTitle) {
        setMeetingTitle(sanitizeTitleForInput(f.name));
      }
    }
  };


  const executeUpload = async (force: boolean = false) => {
    if (!selectedFile) {
      setErrorMsg('Please select a meeting audio or transcript file.');
      return;
    }

    try {
      setIsProcessing(true);
      setErrorMsg('');
      setIsDuplicate(false);
      setActiveStageIdx(0);

      const interval = setInterval(() => {
        setActiveStageIdx((prev) => (prev < stages.length - 1 ? prev + 1 : prev));
      }, 500);

      const formData = new FormData();
      formData.append('file', selectedFile);
      if (meetingTitle.trim()) {
        formData.append('title', meetingTitle.trim());
      }
      formData.append('llm_provider_name', llmProvider);
      if (modelName.trim()) {
        formData.append('model_name', modelName.trim());
      }
      if (apiKey.trim()) {
        formData.append('api_key', apiKey.trim());
      }
      if (force) {
        formData.append('force_upload', 'true');
      }

      const newMeeting = await api.uploadMeeting(formData);
      clearInterval(interval);
      setActiveStageIdx(stages.length - 1);
      onUploadSuccess(newMeeting);
      onClose();
    } catch (err: any) {
      const msg = err.message || 'Failed to process meeting';
      setErrorMsg(msg);
      if (msg.toLowerCase().includes('duplicate')) {
        setIsDuplicate(true);
      }
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    executeUpload(false);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/85 backdrop-blur-md">
      <div className="glass-panel w-full max-w-xl rounded-2xl p-6 sm:p-8 relative shadow-2xl border border-slate-700">
        <button
          onClick={onClose}
          disabled={isProcessing}
          className="absolute right-5 top-5 text-slate-400 hover:text-slate-200 p-1 rounded-lg hover:bg-slate-800 transition"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Modal Header */}
        <div className="flex items-center space-x-2 text-emerald-400 mb-1">
          <Upload className="w-5 h-5" />
          <h2 className="text-xl font-extrabold text-slate-100">Upload Real Meeting</h2>
        </div>
        <p className="text-xs text-slate-400 mb-5">
          Process raw audio, video, or transcripts into verifiable briefs with local Whisper speech recognition.
        </p>

        {errorMsg && (
          <div className="mb-4 p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-300 text-xs flex flex-col gap-2">
            <div className="flex items-start gap-2.5">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5 text-rose-400" />
              <div className="space-y-0.5">
                <strong className="font-semibold block">
                  {isDuplicate ? 'Duplicate Upload Detected' : 'Processing Error'}
                </strong>
                <span>{errorMsg}</span>
              </div>
            </div>
            {isDuplicate && (
              <div className="pt-1 flex gap-2">
                <button
                  type="button"
                  onClick={() => executeUpload(true)}
                  className="px-3 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 font-semibold border border-amber-500/40 text-xs transition flex items-center gap-1.5"
                >
                  <span>Upload Anyway</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            )}
          </div>
        )}

        {isProcessing ? (
          /* Multi-Stage Stepper View */
          <div className="py-4 space-y-4">
            <div className="text-center space-y-1">
              <div className="w-12 h-12 rounded-2xl bg-emerald-500/15 text-emerald-400 flex items-center justify-center mx-auto mb-2 animate-pulse">
                <Loader2 className="w-6 h-6 animate-spin" />
              </div>
              <h3 className="text-sm font-bold text-slate-100">Processing Meeting Pipeline</h3>
              <p className="text-xs text-slate-400 font-mono">
                {stages[activeStageIdx]}
              </p>
            </div>

            <div className="space-y-2 bg-slate-900/80 p-4 rounded-xl border border-slate-800 text-xs">
              {stages.map((stage, idx) => {
                const isDone = idx < activeStageIdx;
                const isCurrent = idx === activeStageIdx;
                return (
                  <div
                    key={idx}
                    className={`flex items-center gap-2.5 transition-all ${
                      isDone
                        ? 'text-emerald-400'
                        : isCurrent
                        ? 'text-slate-100 font-semibold'
                        : 'text-slate-400'
                    }`}
                  >
                    {isDone ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                    ) : isCurrent ? (
                      <div className="w-4 h-4 rounded-full border-2 border-emerald-400 border-t-transparent animate-spin shrink-0" />
                    ) : (
                      <div className="w-4 h-4 rounded-full border border-slate-700 shrink-0" />
                    )}
                    <span>{stage}</span>
                  </div>
                );
              })}
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4 text-xs sm:text-sm">
            {/* STEP 1: File Selector */}
            <div>
              <label className="block text-xs font-bold text-slate-200 mb-1.5 uppercase tracking-wide">
                Step 1: Select Meeting File *
              </label>
              <div className="border-2 border-dashed border-slate-700 hover:border-emerald-500/60 rounded-2xl p-6 text-center bg-slate-900/50 cursor-pointer transition group">
                <input
                  type="file"
                  id="file-upload"
                  onChange={handleFileChange}
                  accept=".txt,.docx,.doc,.pdf,.srt,.vtt,.mp3,.wav,.m4a,.mp4,.mkv,.flac"
                  className="hidden"
                  disabled={isProcessing}
                />
                <label htmlFor="file-upload" className="cursor-pointer block">
                  <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 text-emerald-400 flex items-center justify-center mx-auto mb-2 group-hover:scale-110 transition">
                    <Upload className="w-6 h-6" />
                  </div>
                  <span className="text-slate-200 font-bold block text-xs sm:text-sm">
                    {selectedFile ? selectedFile.name : 'Click to browse or drag & drop meeting file'}
                  </span>
                  <span className="text-slate-400 text-xs mt-1 block">
                    Supports Audio (MP3, WAV, M4A, FLAC), Video (MP4, MKV), TXT, DOCX, PDF, and SRT
                  </span>
                </label>
              </div>

              {selectedFile && (
                <div className="mt-2.5 p-3 rounded-xl bg-slate-900/80 border border-slate-700/80 text-xs flex flex-wrap items-center justify-between gap-2 text-slate-300">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                    <span className="font-semibold text-emerald-400">{selectedFile.name}</span>
                  </div>
                  <div className="flex gap-3 text-slate-400 font-mono">
                    <span>Size: <strong className="text-slate-200">{(selectedFile.size / (1024 * 1024)).toFixed(2)} MB</strong></span>
                  </div>
                </div>
              )}
            </div>

            {/* STEP 2: Meeting Title */}
            <div>
              <label className="block text-xs font-bold text-slate-200 mb-1.5 uppercase tracking-wide">
                Step 2: Meeting Title
              </label>
              <input
                type="text"
                placeholder="e.g. Q3 Architecture & Infrastructure Review"
                value={meetingTitle}
                onChange={(e) => setMeetingTitle(e.target.value)}
                disabled={isProcessing}
                className="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-3.5 py-2.5 text-xs sm:text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
              />
            </div>

            {/* STEP 3: Processing Engine */}
            <div>
              <label className="block text-xs font-bold text-slate-200 mb-1.5 uppercase tracking-wide">
                Step 3: Processing Mode
              </label>
              <div className="bg-slate-900/80 border border-slate-700/80 rounded-xl p-3 space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Cpu className="w-4 h-4 text-emerald-400" />
                    <span className="font-semibold text-slate-200 text-xs">
                      Whisper — Local CPU Transcription
                    </span>
                  </div>
                  <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-mono border border-emerald-500/20">
                    Active Default
                  </span>
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Speech-to-text is executed locally on CPU via OpenAI Whisper with zero cloud upload for complete privacy.
                </p>
              </div>
            </div>

            {/* Modal Actions */}
            <div className="flex justify-end gap-3 pt-3 border-t border-slate-800">
              <button
                type="button"
                onClick={onClose}
                disabled={isProcessing}
                className="px-4 py-2.5 rounded-xl text-xs font-semibold text-slate-400 hover:text-slate-200 hover:bg-slate-800 transition"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isProcessing || !selectedFile}
                className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-400 hover:to-teal-500 disabled:opacity-40 text-slate-950 font-bold text-xs sm:text-sm transition shadow-lg shadow-emerald-500/20 flex items-center gap-2"
              >
                <Sparkles className="w-4 h-4" />
                <span>Process Real Meeting</span>
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};
