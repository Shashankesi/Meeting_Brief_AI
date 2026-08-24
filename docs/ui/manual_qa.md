# Manual QA Verification Plan & Execution Log

## Step-by-Step QA Verification Checklist

| Step | Flow Step | Expected Behavior | Status |
|---|---|---|---|
| **1** | Application Startup | Application boots in **User Mode**. If no user meetings exist, displays the "Welcome to MeetingBrief AI" hero. No demo or research meeting is selected. | PASS |
| **2** | Mode Switching: Demo Mode | Switching to **Demo Mode** displays the synthetic demo meeting with a clear `[DEMO DATA]` badge and top warning banner. | PASS |
| **3** | Mode Switching: Research Mode | Switching to **Research Mode** displays verified benchmark meetings with `[RESEARCH BENCHMARK] [TEST] [VERIFIED]` badges and research tabs. | PASS |
| **4** | Real Transcript Upload | Uploading a transcript in User Mode displays the multi-stage stepper and creates a real meeting with `[USER UPLOAD]`. | PASS |
| **5** | Real Audio Upload (Whisper) | Uploading a WAV/MP3 file decodes audio, transcribes via local CPU Whisper, diaritizes, and extracts structured items. | PASS |
| **6** | Invalid File Handling | Uploading an empty or corrupted file raises a descriptive diagnostic error without crashing. | PASS |
| **7** | Decision Extraction Bug Check | Conversational summary statement ("To summarize: PostgreSQL migration is approved...") is NOT promoted to an action item or decision. | PASS |
| **8** | Evidence Cross-Navigation | Clicking "View Evidence" or evidence badges smoothly scrolls and highlights the originating segment in Transcript Explorer. | PASS |
| **9** | Temporal & Conflict Graphs | Evolution timeline and unresolved conflict cards render accurately based on verified graph states. | PASS |
| **10** | Unannotated Metric State | In user-uploaded meetings without ground truth, metrics show "Available", "Verification Pending", and "Ground truth required". | PASS |
