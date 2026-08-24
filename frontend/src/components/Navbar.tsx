import React from 'react';
import {
  Sparkles,
  FileText,
  BarChart3,
  Tag,
  MessageSquare,
  Clock,
  Cpu,
  Plus,
  GitBranch,
  History,
  Scale,
  Award,
  User,
  FlaskConical,
  PlayCircle,
  ChevronDown
} from 'lucide-react';
import { Meeting, MeetingMode } from '../types';

interface NavbarProps {
  mode: MeetingMode;
  onSelectMode: (mode: MeetingMode) => void;
  meetings: Meeting[];
  selectedMeeting: Meeting | null;
  onSelectMeeting: (m: Meeting) => void;
  activeTab: string;
  onSelectTab: (tab: string) => void;
  onOpenUpload: () => void;
  onOpenPatentDoc?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  mode,
  onSelectMode,
  meetings,
  selectedMeeting,
  onSelectMeeting,
  activeTab,
  onSelectTab,
  onOpenUpload,
  onOpenPatentDoc,
}) => {
  // Navigation tabs for User Mode & Demo Mode
  const userTabs = [
    { id: 'brief', label: 'Brief', icon: FileText },
    { id: 'transcript', label: 'Transcript', icon: MessageSquare },
    { id: 'timeline', label: 'Timeline', icon: Clock },
    { id: 'evidence', label: 'Evidence', icon: GitBranch },
    { id: 'evolution', label: 'Evolution', icon: History },
    { id: 'conflicts', label: 'Conflicts', icon: Scale },
    { id: 'chat', label: 'Ask Meeting', icon: Sparkles },
  ];

  // Navigation tabs for Research Mode
  const researchTabs = [
    { id: 'evaluation', label: 'Research Dashboard', icon: BarChart3 },
    { id: 'annotations', label: 'Annotation Studio', icon: Tag },
    { id: 'ablation', label: 'Ablations & Experiments', icon: Cpu },
    { id: 'evidence', label: 'Claim-Evidence Graph', icon: GitBranch },
    { id: 'evolution', label: 'Temporal Engine', icon: History },
    { id: 'conflicts', label: 'Conflict Analysis', icon: Scale },
  ];

  const currentTabs = mode === 'research' ? researchTabs : userTabs;

  return (
    <header className="sticky top-0 z-50 bg-slate-900/95 backdrop-blur-md border-b border-slate-800 text-slate-100 shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Main Navbar Row */}
        <div className="flex items-center justify-between h-16 gap-3">
          {/* Logo & Brand */}
          <div className="flex items-center space-x-3 shrink-0">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center shadow-md shadow-emerald-500/20">
              <Sparkles className="w-5 h-5 text-slate-950" />
            </div>
            <div>
              <span className="font-extrabold text-lg tracking-tight bg-gradient-to-r from-emerald-400 via-teal-200 to-cyan-300 bg-clip-text text-transparent">
                MeetingBrief AI
              </span>
              <p className="text-[10px] text-slate-400 font-mono hidden sm:block">
                Evidence-Grounded Intelligence
              </p>
            </div>
          </div>

          {/* Mode Switcher Pills (User Mode / Research Mode / Demo Mode) */}
          <div className="flex items-center bg-slate-950/80 p-1 rounded-xl border border-slate-800 shrink-0">
            <button
              onClick={() => onSelectMode('user')}
              className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'user'
                  ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <User className="w-3.5 h-3.5" />
              <span>User Mode</span>
            </button>

            <button
              onClick={() => onSelectMode('research')}
              className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'research'
                  ? 'bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <FlaskConical className="w-3.5 h-3.5" />
              <span>Research Mode</span>
            </button>

            <button
              onClick={() => onSelectMode('demo')}
              className={`flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                mode === 'demo'
                  ? 'bg-purple-600/20 text-purple-400 border border-purple-500/30 shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <PlayCircle className="w-3.5 h-3.5" />
              <span>Demo Mode</span>
            </button>
          </div>

          {/* Right Actions: Meeting Selector & Upload */}
          <div className="flex items-center space-x-2 shrink-0">
            {mode === 'research' && onOpenPatentDoc && (
              <button
                onClick={onOpenPatentDoc}
                className="hidden lg:inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300 hover:bg-amber-500/20 text-xs font-semibold transition"
              >
                <Award className="w-3.5 h-3.5" />
                <span>Invention Disclosure</span>
              </button>
            )}

            {meetings.length > 0 && (
              <div className="relative">
                <select
                  aria-label="Current Meeting"
                  className="bg-slate-800 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 pr-6 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 max-w-[180px] sm:max-w-xs truncate appearance-none font-medium"
                  value={selectedMeeting?.id || ''}
                  onChange={(e) => {
                    const m = meetings.find((item) => item.id === Number(e.target.value));
                    if (m) onSelectMeeting(m);
                  }}
                >
                  {meetings.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.title}
                    </option>
                  ))}
                </select>
                <ChevronDown className="w-3.5 h-3.5 text-slate-400 absolute right-2 top-2 pointer-events-none" />
              </div>
            )}

            <button
              onClick={onOpenUpload}
              className="flex items-center space-x-1.5 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-400 hover:to-teal-500 text-slate-950 font-bold px-3 py-1.5 rounded-lg text-xs transition-all shadow-md shadow-emerald-500/20"
            >
              <Plus className="w-3.5 h-3.5 stroke-[2.5]" />
              <span className="hidden sm:inline">Upload Meeting</span>
              <span className="sm:hidden">Upload</span>
            </button>
          </div>
        </div>

        {/* Secondary Navigation Row for Active Mode */}
        {selectedMeeting && (
          <nav className="flex items-center space-x-1 overflow-x-auto py-2 border-t border-slate-800/80 no-scrollbar text-xs">
            {currentTabs.map((t) => {
              const Icon = t.icon;
              const isActive = activeTab === t.id;
              const isResearchTab = mode === 'research';
              return (
                <button
                  key={t.id}
                  onClick={() => onSelectTab(t.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg font-medium whitespace-nowrap transition-all ${
                    isActive
                      ? isResearchTab
                        ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/30'
                        : 'bg-blue-500/15 text-blue-400 border border-blue-500/30'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{t.label}</span>
                </button>
              );
            })}
          </nav>
        )}
      </div>
    </header>
  );
};
