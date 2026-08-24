# Final Pipeline Algorithms & Formal Specifications

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Scope**: Algorithmic specifications matching backend services in `backend/app/services/`.

---

## Algorithm 1: End-to-End Meeting-to-Brief Processing

```
INPUT:  File path F, file extension Ext, LLM provider Provider, force upload flag Force
OUTPUT: Meeting brief Brief, Quantitative metrics Metrics, Persisted Database record M

1. Validate file F:
   a. If size(F) == 0: Raise AudioProcessingError("Uploaded file is empty (0 bytes)")
   b. If size(F) > 250 MB: Raise AudioProcessingError("File exceeds maximum allowed size")
   c. If Ext not in {mp3, wav, m4a, mp4, mkv, flac, ogg, webm, txt, docx, pdf, srt}:
         Raise AudioProcessingError("Unsupported media format")
         
2. Check for Duplicate Upload:
   a. Compute Hash = SHA256(bytes(F))
   b. If (not Force) and DB.find(Meeting.file_hash == Hash and Meeting.status == "completed"):
         Raise HTTP 409 Conflict ("Duplicate meeting detected")

3. Extract or Transcribe Text:
   a. If Ext is Audio/Video:
         AudioArray = PyAV.decode_and_resample(F, rate=16000, channels=1, dtype=float32)
         If energy(AudioArray) < 1e-7: Raise AudioProcessingError("No intelligible speech detected")
         Model = Whisper.load_cached_singleton("tiny", device="cpu")
         RawText = Model.transcribe(AudioArray, fp16=False)
   b. Else:
         RawText = ExtractDocumentText(F, Ext)

4. Speaker Attribution & Segmentation:
   Segments, Participants, Duration = ParseTranscriptToSegments(RawText)
   CleanSegments = PreprocessAndClean(Segments)

5. Multi-Stage 11-Class Extraction:
   Extractions = ExtractTaxonomyEntities(CleanSegments, Provider)

6. Grounding & Verification:
   GroundedDecisions = GroundClaimsWithEvidence(Extractions.Decisions, CleanSegments, "decision")
   GroundedActions = GroundClaimsWithEvidence(Extractions.ActionItems, CleanSegments, "action_item")
   Graph = BuildClaimsAndEvidenceGraph(CleanSegments, Extractions)
   Evolutions = TrackTemporalEvolution(CleanSegments)
   Conflicts = DetectAndResolveConflicts(CleanSegments, Graph.Claims, Evolutions)
   VerifiedClaims, VerifMetrics = VerifyAllClaims(Graph.Claims, CleanSegments, Conflicts)

7. Brief Synthesis & Telemetry:
   ExecSummary, Agenda = SynthesizeBrief(CleanSegments, GroundedDecisions, GroundedActions, Conflicts, Provider)
   RecordTelemetryTimings(DecodeTime, TranscribeTime, ExtractTime, GroundTime, TemporalTime)

8. Commit to Database and Return M.
```

---

## Algorithm 2: Claim–Evidence Verification

```
INPUT:  List of extracted claims C = {c_1, c_2, ..., c_n}, List of clean transcript segments S = {s_1, ..., s_m}
OUTPUT: List of grounded claims with evidence bindings G = {g_1, ..., g_n}

1. For each claim c in C:
   a. Tokenize claim text T_c = TokenSet(c.text)
   b. CandidateMatches = []
   c. For each segment s in S:
         T_s = TokenSet(s.clean_text)
         OverlapScore = |T_c ∩ T_s| / |T_c|
         If OverlapScore >= 0.35:
            CandidateMatches.append((s.segment_index, s.clean_text, OverlapScore))
   d. If CandidateMatches is not empty:
         Sort CandidateMatches descending by OverlapScore
         BestMatch = CandidateMatches[0]
         g = {
             claim: c.text,
             speaker_name: c.speaker_name,
             evidence_segment_ids: [m[0] for m in CandidateMatches],
             evidence_quote: BestMatch[1],
             confidence_score: ComputeSufficiencyScore(c, BestMatch),
             verification_status: "SUPPORTED"
         }
   e. Else:
         g = {
             claim: c.text,
             speaker_name: c.speaker_name,
             evidence_segment_ids: [],
             evidence_quote: "Evidence unavailable in verbatim transcript",
             confidence_score: 0.30,
             verification_status: "UNSUPPORTED"
         }
   f. Append g to G.
2. Return G.
```

---

## Algorithm 3: Temporal Decision & Action Evolution (FSM)

```
INPUT:  Chronological sequence of clean transcript segments S = (s_1, s_2, ..., s_m)
OUTPUT: List of decision evolution lineages D_evo, List of action evolution lineages A_evo

1. Cluster segments by technical subject Subj using topic keyword patterns:
   Clusters = GroupBySubject(S)

2. For each Subject, SegmentCluster in Clusters:
   CurrentState = NULL
   EvolutionStages = []
   
   For each segment s in SegmentCluster:
      Text = s.clean_text
      
      If MatchesProposalPattern(Text):
         CurrentState = "PROPOSAL"
         EvolutionStages.append({ stage: "PROPOSAL", text: Text, speaker: s.speaker_name, ts: s.timestamp_start })
      
      Else If MatchesObjectionPattern(Text):
         CurrentState = "OBJECTION"
         EvolutionStages.append({ stage: "OBJECTION", text: Text, speaker: s.speaker_name, ts: s.timestamp_start })
         
      Else If MatchesModificationPattern(Text):
         CurrentState = "MODIFICATION"
         EvolutionStages.append({ stage: "MODIFICATION", text: Text, speaker: s.speaker_name, ts: s.timestamp_start })
         
      Else If MatchesFinalDecisionPattern(Text):
         CurrentState = "FINAL_DECISION"
         EvolutionStages.append({ stage: "FINAL_DECISION", text: Text, speaker: s.speaker_name, ts: s.timestamp_start })
         
   If len(EvolutionStages) >= 2:
      D_evo.append({
         decision_subject: Subject,
         initial_proposal: EvolutionStages[0].text,
         final_decision: EvolutionStages[-1].text,
         status: (CurrentState == "FINAL_DECISION") ? "CONFIRMED" : "OPEN",
         lineage: EvolutionStages
      })

3. Repeat FSM progression for Action Item deadline and owner amendments -> A_evo.
4. Return D_evo, A_evo.
```

---

## Algorithm 4: Conflict Detection & Resolution

```
INPUT:  Transcript segments S, Verified Claims C, Action Evolutions A_evo, Decision Evolutions D_evo
OUTPUT: List of detected conflicts Conflicts

1. Detect Deadline & Decision Disagreements:
   For each pair of claims (c_i, c_j) sharing common entity / task:
      If c_i.deadline != c_j.deadline and |c_i.timestamp - c_j.timestamp| > 0:
         Check if a later consensus statement c_k resolves the difference:
            If consensus found at t_k > t_j:
               Conflicts.append({
                  conflict_type: "DEADLINE_AMENDMENT",
                  status: "RESOLVED",
                  resolved_value: c_k.deadline,
                  claim_ids: [c_i.id, c_j.id, c_k.id]
               })
            Else:
               Conflicts.append({
                  conflict_type: "CONTRADICTORY_DEADLINES",
                  status: "OPEN",
                  description: "Unreconciled deadline disagreement between " + c_i.speaker + " and " + c_j.speaker,
                  claim_ids: [c_i.id, c_j.id]
               })

2. Detect Contested Owner Assignments:
   For each task T with multiple distinct speaker commitments:
      If no explicit final supervisor assignment observed:
         Conflicts.append({
            conflict_type: "MULTIPLE_OWNERS_DISPUTE",
            status: "OPEN",
            description: "Competing ownership claims for task: " + T.name
         })

3. Return Conflicts.
```

---

## Algorithm 5: Evidence Sufficiency Scoring

```
INPUT:  Extracted claim c, Matched transcript segment s
OUTPUT: Composite confidence score S_comp in [0.0, 1.0], Confidence rationale Explanation

1. Token Overlap Score:
   S_tok = |TokenSet(c.text) ∩ TokenSet(s.clean_text)| / |TokenSet(c.text)|

2. Speaker Consistency Score:
   If c.speaker_name == s.speaker_name:
      S_spk = 1.0
   Else If c.speaker_name in s.clean_text:
      S_spk = 0.85
   Else:
      S_spk = 0.60

3. Commitment Strength:
   If MatchesStrongCommitment(s.clean_text):
      S_com = 1.0
   Else If MatchesTentativeCommitment(s.clean_text):
      S_com = 0.70
   Else:
      S_com = 0.50

4. Compute Weighted Composite:
   S_comp = (0.50 * S_tok) + (0.30 * S_spk) + (0.20 * S_com)
   S_comp = min(1.0, max(0.0, round(S_comp, 2)))

5. Explanation:
   Explanation = "Token overlap: " + (S_tok*100)% + ", Speaker alignment: " + S_spk + ", Commitment strength: " + S_com
   
6. Return S_comp, Explanation.
```
