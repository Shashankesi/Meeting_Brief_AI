import React from 'react';
import { Sparkles, Upload, Mic, Video, FileText, ShieldCheck, ArrowRight } from 'lucide-react';

interface WelcomeHeroProps {
  onOpenUpload: () => void;
  onSwitchToDemo?: () => void;
}

export const WelcomeHero: React.FC<WelcomeHeroProps> = ({ onOpenUpload, onSwitchToDemo }) => {
  return (
    <div className="py-12 sm:py-16 max-w-4xl mx-auto text-center px-4">
      {/* Central Badge */}
      <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-semibold mb-6 animate-pulse">
        <Sparkles className="w-4 h-4" />
        <span>Evidence-Grounded Meeting Intelligence</span>
      </div>

      {/* Main Heading */}
      <h1 className="text-3xl sm:text-5xl font-extrabold text-slate-100 tracking-tight leading-tight mb-4">
        Turn raw meetings into{' '}
        <span className="bg-gradient-to-r from-emerald-400 via-teal-300 to-cyan-400 bg-clip-text text-transparent">
          verifiable, citation-backed briefs
        </span>
      </h1>

      {/* Subheading */}
      <p className="text-sm sm:text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed mb-8">
        Upload your meeting recording or transcript. Every decision, action item, and risk is strictly grounded to timestamped audio evidence with zero fabricated hallucination.
      </p>

      {/* Primary Call to Action */}
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-12">
        <button
          onClick={onOpenUpload}
          className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-8 py-3.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-400 hover:to-teal-500 text-slate-950 font-bold text-sm sm:text-base shadow-lg shadow-emerald-500/25 transition-all transform hover:-translate-y-0.5 active:translate-y-0"
        >
          <Upload className="w-5 h-5" />
          <span>Upload Meeting</span>
        </button>

        {onSwitchToDemo && (
          <button
            onClick={onSwitchToDemo}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-slate-900/80 hover:bg-slate-800 border border-slate-700 text-slate-300 hover:text-slate-100 font-semibold text-sm transition"
          >
            <span>Explore Demo Data</span>
            <ArrowRight className="w-4 h-4 text-purple-400" />
          </button>
        )}
      </div>

      {/* Supported Formats Card Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-left max-w-3xl mx-auto">
        <div className="glass-panel p-5 rounded-xl border-slate-800/80 hover:border-slate-700 transition">
          <div className="w-9 h-9 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center mb-3">
            <Mic className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-slate-200 mb-1">Audio Recordings</h2>
          <p className="text-xs text-slate-400 leading-relaxed">
            MP3, WAV, M4A, FLAC. Transcribed locally with Whisper speech recognition on CPU.
          </p>
        </div>

        <div className="glass-panel p-5 rounded-xl border-slate-800/80 hover:border-slate-700 transition">
          <div className="w-9 h-9 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center mb-3">
            <Video className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-slate-200 mb-1">Video Files</h2>
          <p className="text-xs text-slate-400 leading-relaxed">
            MP4, MKV, WebM. Audio streams automatically extracted, decoded, and diarized.
          </p>
        </div>

        <div className="glass-panel p-5 rounded-xl border-slate-800/80 hover:border-slate-700 transition">
          <div className="w-9 h-9 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mb-3">
            <FileText className="w-4 h-4" />
          </div>
          <h2 className="text-sm font-bold text-slate-200 mb-1">Transcripts & Notes</h2>
          <p className="text-xs text-slate-400 leading-relaxed">
            TXT, DOCX, PDF, SRT. Structured multi-turn speaker extraction and evidence binding.
          </p>
        </div>
      </div>

      {/* Trust & Privacy Footer */}
      <div className="mt-12 inline-flex items-center gap-2 text-xs text-slate-400 bg-slate-900/60 px-4 py-2 rounded-lg border border-slate-800">
        <ShieldCheck className="w-4 h-4 text-emerald-400" />
        <span>Zero-Cloud Privacy Option • Local CPU Whisper • Strict Graph Grounding</span>
      </div>
    </div>
  );
};
