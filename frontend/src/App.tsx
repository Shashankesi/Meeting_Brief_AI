import React, { useState, useEffect, useCallback } from 'react';
import { Navbar } from './components/Navbar';
import { MeetingBriefView } from './components/MeetingBriefView';
import { TranscriptExplorer } from './components/TranscriptExplorer';
import { MeetingTimeline } from './components/MeetingTimeline';
import { AskTheMeeting } from './components/AskTheMeeting';
import { AnnotationStudio } from './components/AnnotationStudio';
import { ResearchDashboard } from './components/ResearchDashboard';
import { AblationExperiments } from './components/AblationExperiments';
import { UploadModal } from './components/UploadModal';
import { EvidenceExplorer } from './components/EvidenceExplorer';
import { EvolutionTimeline } from './components/EvolutionTimeline';
import { ConflictDashboard } from './components/ConflictDashboard';
import { PatentDocModal } from './components/PatentDocModal';
import { WelcomeHero } from './components/WelcomeHero';
import { Meeting, MeetingMode } from './types';
import { api } from './services/api';
import { Sparkles, AlertCircle, RefreshCw, Upload, PlayCircle, Info } from 'lucide-react';

export function App() {
  const [mode, setMode] = useState<MeetingMode>('user');
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [selectedMeeting, setSelectedMeeting] = useState<Meeting | null>(null);
  const [activeTab, setActiveTab] = useState<string>('brief');
  const [highlightedSegmentIndex, setHighlightedSegmentIndex] = useState<number | null>(null);
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [isPatentDocOpen, setIsPatentDocOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMeetingsForMode = useCallback(async (targetMode: MeetingMode, selectMeetingId?: number) => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await api.listMeetings(targetMode);
      setMeetings(data);

      if (data.length > 0) {
        if (selectMeetingId) {
          const found = data.find((m) => m.id === selectMeetingId);
          setSelectedMeeting(found || data[0]);
        } else {
          setSelectedMeeting(data[0]);
        }
      } else {
        setSelectedMeeting(null);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to connect to MeetingBrief AI backend service.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMeetingsForMode(mode);
  }, [mode, fetchMeetingsForMode]);

  const handleSelectMode = (newMode: MeetingMode) => {
    setMode(newMode);
    if (newMode === 'research') {
      setActiveTab('evaluation');
    } else {
      setActiveTab('brief');
    }
  };

  const handleNavigateToSegment = (segIndex: number) => {
    setHighlightedSegmentIndex(segIndex);
    setActiveTab('transcript');
  };

  const handleUploadSuccess = (newMeeting: Meeting) => {
    // Automatically switch to user mode and select the newly uploaded meeting
    setMode('user');
    fetchMeetingsForMode('user', newMeeting.id);
    setActiveTab('brief');
  };

  const handleSpeakerRenamed = (updatedMeeting: Meeting) => {
    setSelectedMeeting(updatedMeeting);
    setMeetings((prev) =>
      prev.map((m) => (m.id === updatedMeeting.id ? updatedMeeting : m))
    );
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col selection:bg-emerald-500/30 selection:text-emerald-200">
      {/* Top Navbar */}
      <Navbar
        mode={mode}
        onSelectMode={handleSelectMode}
        meetings={meetings}
        selectedMeeting={selectedMeeting}
        onSelectMeeting={(m) => setSelectedMeeting(m)}
        activeTab={activeTab}
        onSelectTab={(t) => setActiveTab(t)}
        onOpenUpload={() => setIsUploadOpen(true)}
        onOpenPatentDoc={() => setIsPatentDocOpen(true)}
      />

      {/* Demo Mode Notice Banner */}
      {mode === 'demo' && selectedMeeting && (
        <div className="bg-purple-950/70 border-b border-purple-800/60 py-2.5 px-4">
          <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-2 text-purple-200">
              <Sparkles className="w-4 h-4 text-purple-400 shrink-0" />
              <span>
                <strong>You're viewing demonstration data.</strong> Upload your own real meeting recording to generate a verified brief.
              </span>
            </div>
            <button
              onClick={() => setIsUploadOpen(true)}
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-purple-600 hover:bg-purple-500 text-slate-950 font-bold transition shadow-sm shrink-0"
            >
              <Upload className="w-3.5 h-3.5" />
              <span>Upload Real Meeting</span>
            </button>
          </div>
        </div>
      )}

      {/* Main Content Workspace */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-6 pb-12">
        {isLoading && meetings.length === 0 ? (
          <div className="flex flex-col items-center justify-center min-h-[60vh] space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-emerald-500/20 text-emerald-400 flex items-center justify-center animate-pulse">
              <Sparkles className="w-6 h-6" />
            </div>
            <p className="text-sm font-semibold text-slate-300">
              Loading MeetingBrief AI workspace...
            </p>
          </div>
        ) : error ? (
          <div className="max-w-lg mx-auto my-16 p-6 glass-panel rounded-2xl border-rose-500/30 text-center space-y-4">
            <AlertCircle className="w-10 h-10 text-rose-400 mx-auto" />
            <h3 className="text-lg font-bold text-slate-200">Backend Connection Notice</h3>
            <p className="text-xs text-slate-400 leading-relaxed">{error}</p>
            <button
              onClick={() => fetchMeetingsForMode(mode)}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 transition"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              Retry Connection
            </button>
          </div>
        ) : mode === 'user' && (!selectedMeeting || meetings.length === 0) ? (
          /* User Mode Welcome Hero & Empty State */
          <WelcomeHero
            onOpenUpload={() => setIsUploadOpen(true)}
            onSwitchToDemo={() => handleSelectMode('demo')}
          />
        ) : selectedMeeting ? (
          <div>
            {activeTab === 'brief' && (
              <MeetingBriefView
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'transcript' && (
              <TranscriptExplorer
                meeting={selectedMeeting}
                highlightedSegmentIndex={highlightedSegmentIndex}
                onSpeakerRenamed={handleSpeakerRenamed}
              />
            )}

            {activeTab === 'timeline' && (
              <MeetingTimeline
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'chat' && (
              <AskTheMeeting
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'evidence' && (
              <EvidenceExplorer
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'evolution' && (
              <EvolutionTimeline
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'conflicts' && (
              <ConflictDashboard
                meeting={selectedMeeting}
                onNavigateToSegment={handleNavigateToSegment}
              />
            )}

            {activeTab === 'annotations' && (
              <AnnotationStudio
                meeting={selectedMeeting}
                onAnnotationsUpdated={() => fetchMeetingsForMode(mode, selectedMeeting.id)}
              />
            )}

            {activeTab === 'evaluation' && (
              <div className="space-y-8">
                <ResearchDashboard meeting={selectedMeeting} />
              </div>
            )}

            {activeTab === 'ablation' && (
              <div className="space-y-8">
                <AblationExperiments meeting={selectedMeeting} />
              </div>
            )}
          </div>
        ) : (
          <div className="glass-panel rounded-2xl p-12 text-center my-16 max-w-md mx-auto space-y-4">
            <Sparkles className="w-10 h-10 text-emerald-400 mx-auto" />
            <h3 className="text-lg font-bold text-slate-200">No Meetings in this Mode</h3>
            <p className="text-xs text-slate-400">
              {mode === 'research'
                ? 'No verified research benchmark meetings are loaded in the database.'
                : mode === 'demo'
                ? 'No demo meetings are currently seeded in the database.'
                : 'Upload a recording to generate your first meeting brief.'}
            </p>
          </div>
        )}
      </main>

      {/* Upload Modal */}
      <UploadModal
        isOpen={isUploadOpen}
        onClose={() => setIsUploadOpen(false)}
        onUploadSuccess={handleUploadSuccess}
      />

      {/* Patent / Invention Disclosure Modal (Accessible from Research Mode) */}
      {selectedMeeting && (
        <PatentDocModal
          meeting={selectedMeeting}
          isOpen={isPatentDocOpen}
          onClose={() => setIsPatentDocOpen(false)}
        />
      )}
    </div>
  );
}

export default App;
