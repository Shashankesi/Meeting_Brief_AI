# Final Teacher Demonstration Script & Walkthrough

**Demo Duration**: ~6–8 Minutes  
**Target Audience**: Academic Reviewers, Research Advisors, Patent Evaluation Committee.

---

## 1. Problem Statement (30 Seconds)
- *"Welcome. In modern enterprises, multi-party meetings produce critical decisions, technical agreements, and task commitments. When teams use standard LLM tools like ChatGPT or Gemini directly on transcripts, they face four severe failure modes: hallucinating unmade commitments, misassigning task owners, inverting amended deadlines, and silently dropping organizational conflicts."*

## 2. Why Conventional Summarization Fails (45 Seconds)
- *"Direct generative summarization treats dialogue as a flat block of text. It lacks speaker awareness, has no concept of conversational time, and cannot verify whether a summary sentence is actually grounded in a verbatim utterance. Our system introduces an intermediate Claim–Evidence–Temporal Verification Graph to solve this."*

## 3. Upload & Audio Ingestion (30 Seconds)
- *Action*: Navigate to **User Mode** in the frontend. Click **Upload Meeting**.
- *"Notice that User Mode starts completely clean with zero fake meetings. We select a real meeting audio file (.wav). The backend decodes it in-process using PyAV directly to 16 kHz mono float32 without invoking external ffmpeg binaries. SHA-256 duplicate detection guards against accidental re-uploads."*

## 4. Local Whisper Transcription (30 Seconds)
- *"The audio is transcribed entirely locally on CPU using a thread-safe singleton cache of OpenAI Whisper. No audio data or transcript text leaves the local machine, guaranteeing privacy."*

## 5. 11-Class Information Extraction (60 Seconds)
- *Action*: Open the processed meeting brief.
- *"Our extraction engine classifies dialogue turns into 11 semantic classes. Notice that conversational questions and tentative suggestions (*'We might consider... '*) are strictly filtered out so they are never falsely promoted to binding decisions."*

## 6. Bidirectional Evidence Grounding (60 Seconds)
- *Action*: Click on any Decision or Action Item's **"View Evidence"** badge.
- *"Every extracted item is anchored to an exact transcript turn. Clicking 'View Evidence' navigates to the exact timestamp and highlights the verbatim quote. The sufficiency scorer evaluates token overlap, speaker alignment, and verbal commitment strength."*

## 7. Temporal Evolution & FSM Tracking (60 Seconds)
- *Action*: Navigate to the **Temporal Evolution** tab.
- *"Here is our finite state machine in action. In this meeting, an engineer initially proposed deploying on Friday, an objection was raised regarding weekend support, and the team modified the decision to Monday morning. The baseline recorded the obsolete Friday date, but our FSM accurately traced the lineage and committed only the final Monday consensus."*

## 8. Conflict Detection Engine (45 Seconds)
- *Action*: Open the **Conflicts** tab.
- *"When two engineers claimed ownership of the payment gateway, our engine detected the contradiction and flagged it as an OPEN conflict in the brief rather than arbitrarily picking one person."*

## 9. Final Executive Brief & Persistence (60 Seconds)
- *Action*: Refresh the browser.
- *"All decisions, action items, evidence edges, and temporal timelines are persisted in SQLite/PostgreSQL. Refreshing the browser or restarting the backend keeps the verified brief immediately accessible."*

## 10. Research Benchmark & Ablation (60 Seconds)
- *Action*: Switch to **Research Benchmark** mode.
- *"Under Research Mode, we have our frozen benchmark test set. Our controlled ablation from A0 to A4b proves that combining speaker awareness with evidence grounding and temporal state machines drops the unsupported hallucination rate from 20.0% to 0.0% while boosting Decision F1 to 1.00."*

## 11. Technical Contribution & Patent Package (60 Seconds)
- *"Our contribution is not Whisper or PyAV, but the Claim–Evidence–Temporal Verification Graph architecture that turns raw speech recognition into verified, auditable business intelligence."*

## 12. Transparent Limitations (30 Seconds)
- *"We are transparent about our limitations: our research benchmark currently consists of 5 curated technical sessions ($N=5$), Whisper CPU transcription takes ~1 second per audio minute, and expanding to large-scale cross-domain corpora is our next phase."*
