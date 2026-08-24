import React, { useState, useEffect } from 'react';
import { Meeting } from '../types';
import { api } from '../services/api';
import { FileText, Download, X, Copy, Check, Sparkles } from 'lucide-react';

interface PatentDocModalProps {
  meeting: Meeting;
  isOpen: boolean;
  onClose: () => void;
}

export function PatentDocModal({ meeting, isOpen, onClose }: PatentDocModalProps) {
  const [docContent, setDocContent] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [copied, setCopied] = useState<boolean>(false);

  useEffect(() => {
    if (isOpen) {
      setLoading(true);
      api.getPatentDoc(meeting.id)
        .then((text) => setDocContent(text))
        .catch((err) => setDocContent('Failed to fetch patent documentation.'))
        .finally(() => setLoading(false));
    }
  }, [isOpen, meeting.id]);

  if (!isOpen) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(docContent);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const blob = new Blob([docContent], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Invention_Disclosure_Meeting_${meeting.id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
      <div className="glass-panel w-full max-w-4xl max-h-[85vh] rounded-2xl border-slate-700/60 shadow-2xl flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
        {/* Header */}
        <div className="px-6 py-4 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
              <FileText className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-100">Potential Invention Documentation</h3>
              <p className="text-xs text-slate-400">Technical disclosure & architecture specification for IP-cell review</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-900 border border-slate-700 text-xs font-semibold text-slate-300 hover:text-slate-100 transition"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              {copied ? 'Copied' : 'Copy'}
            </button>
            <button
              onClick={handleDownload}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-amber-500 text-slate-950 text-xs font-bold hover:bg-amber-400 transition"
            >
              <Download className="w-3.5 h-3.5" /> Download MD
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-xl text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto flex-1 bg-slate-950/60 font-mono text-xs text-slate-300 leading-relaxed whitespace-pre-wrap selection:bg-amber-500/20 selection:text-amber-200">
          {loading ? (
            <div className="p-12 text-center text-slate-400">Generating technical architecture disclosure...</div>
          ) : (
            docContent
          )}
        </div>
      </div>
    </div>
  );
}
