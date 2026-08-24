import React, { useState } from 'react';
import { Send, Sparkles, ExternalLink, ShieldAlert, Bot, User, CheckCircle } from 'lucide-react';
import { Meeting, ChatResponse } from '../types';
import { api } from '../services/api';

interface AskTheMeetingProps {
  meeting: Meeting;
  onNavigateToSegment: (segmentIndex: number) => void;
}

interface Message {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  evidence?: ChatResponse;
}

export const AskTheMeeting: React.FC<AskTheMeetingProps> = ({
  meeting,
  onNavigateToSegment,
}) => {
  const [inputQuery, setInputQuery] = useState('');
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      sender: 'assistant',
      text: `Hello! I am your Evidence-Grounded Meeting Assistant. Ask me any factual question regarding "${meeting.title}". I strictly answer using verifiable transcript citations and will explicitly state if information is unrecorded.`,
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);

  const sampleQuestions = [
    'What decisions were made?',
    'What tasks are due this Friday?',
    'Why was PostgreSQL selected for the database?',
    'What potential risks or blockers were raised?',
    'What tasks were assigned to Shashank?',
  ];

  const handleSend = async (queryText?: string) => {
    const q = queryText || inputQuery;
    if (!q.trim() || isLoading) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      sender: 'user',
      text: q,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    setIsLoading(true);

    try {
      const resp = await api.askMeeting(meeting.id, q);
      const aiMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: resp.answer,
        evidence: resp,
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch (err) {
      const errorMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'assistant',
        text: 'Error querying meeting evidence. Please try again.',
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-6 pb-12 max-w-4xl mx-auto">
      {/* Header */}
      <div className="glass-panel rounded-2xl p-6">
        <div className="flex items-center space-x-2 text-emerald-400 mb-1">
          <Sparkles className="w-5 h-5" />
          <h2 className="text-xl font-bold text-slate-100">Ask the Meeting (Evidence-Grounded QA)</h2>
        </div>
        <p className="text-xs text-slate-400">
          The assistant is strictly constrained to source meeting evidence. Answers are accompanied by verifiable timestamps and quotes.
        </p>

        {/* Quick Suggestion Chips */}
        <div className="mt-4 flex flex-wrap gap-2">
          {sampleQuestions.map((sq, idx) => (
            <button
              key={idx}
              onClick={() => handleSend(sq)}
              disabled={isLoading}
              className="text-xs px-3 py-1.5 rounded-lg bg-slate-900/80 hover:bg-slate-800 text-slate-300 border border-slate-700 hover:border-emerald-500/40 transition text-left"
            >
              {sq}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Messages Log */}
      <div className="space-y-4">
        {messages.map((m) => {
          const isUser = m.sender === 'user';
          return (
            <div
              key={m.id}
              className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}
            >
              {!isUser && (
                <div className="w-8 h-8 rounded-lg bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400 shrink-0 mt-1">
                  <Bot className="w-4 h-4" />
                </div>
              )}

              <div
                className={`max-w-2xl rounded-2xl p-4 sm:p-5 text-sm ${
                  isUser
                    ? 'bg-emerald-600 text-slate-950 font-medium rounded-tr-none'
                    : 'glass-panel rounded-tl-none text-slate-200'
                }`}
              >
                <p className="leading-relaxed whitespace-pre-line">{m.text}</p>

                {/* Grounding Evidence Box if present */}
                {m.evidence && m.evidence.has_evidence && m.evidence.evidence_quote && (
                  <div className="mt-3 pt-3 border-t border-slate-700/60 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-mono text-emerald-400 font-semibold flex items-center gap-1">
                        <CheckCircle className="w-3.5 h-3.5" />
                        Grounded Evidence ({Math.round(m.evidence.confidence_score * 100)}% Conf.)
                      </span>
                      {m.evidence.timestamp && (
                        <span className="text-slate-400 font-mono text-xs">
                          {m.evidence.timestamp}
                        </span>
                      )}
                    </div>

                    <p className="text-xs text-slate-400 italic bg-slate-950/60 p-2.5 rounded-lg border border-slate-800">
                      "{m.evidence.evidence_quote}"
                    </p>

                    {m.evidence.evidence_segment_ids && m.evidence.evidence_segment_ids.length > 0 && (
                      <button
                        onClick={() => onNavigateToSegment(m.evidence!.evidence_segment_ids[0])}
                        className="flex items-center gap-1 text-xs px-2 py-1 rounded bg-slate-800 hover:bg-emerald-500 hover:text-slate-950 text-emerald-400 font-medium transition"
                      >
                        <ExternalLink className="w-3 h-3" />
                        Jump to Transcript Segment #{m.evidence.evidence_segment_ids[0]}
                      </button>
                    )}
                  </div>
                )}

                {m.evidence && !m.evidence.has_evidence && (
                  <div className="mt-3 pt-3 border-t border-slate-700/60 flex items-center gap-1.5 text-xs text-amber-400">
                    <ShieldAlert className="w-3.5 h-3.5" />
                    <span>Strict Evidence Refusal: No verifiable source found in transcript.</span>
                  </div>
                )}
              </div>

              {isUser && (
                <div className="w-8 h-8 rounded-lg bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-300 shrink-0 mt-1">
                  <User className="w-4 h-4" />
                </div>
              )}
            </div>
          );
        })}

        {isLoading && (
          <div className="flex gap-3 justify-start">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-emerald-400 shrink-0">
              <Bot className="w-4 h-4 animate-pulse" />
            </div>
            <div className="glass-panel rounded-2xl rounded-tl-none p-4 text-xs text-slate-400 flex items-center space-x-2">
              <div className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
              <span>Retrieving transcript evidence and verifying consistency...</span>
            </div>
          </div>
        )}
      </div>

      {/* Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="relative sticky bottom-4"
      >
        <input
          type="text"
          placeholder="Ask a question about meeting decisions, action items, or technical consensus..."
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          disabled={isLoading}
          className="w-full glass-panel border-slate-700/80 rounded-2xl pl-5 pr-14 py-3.5 text-sm text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 shadow-xl"
        />
        <button
          type="submit"
          disabled={!inputQuery.trim() || isLoading}
          className="absolute right-2.5 top-2.5 p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-40 text-slate-950 transition font-semibold"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};
