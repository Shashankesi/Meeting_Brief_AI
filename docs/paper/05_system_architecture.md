# Section 4: System Architecture & Algorithms

The system architecture comprises three interconnected operational tiers:

```
[ Tier 1: Ingestion & Local Speech Recognition ]
  Raw Media -> In-process PyAV Resampler (16kHz Mono float32) -> Thread-Safe Local Whisper CPU -> Timestamped Turns

[ Tier 2: Claim–Evidence–Temporal Verification Graph ]
  11-Class Extractor -> Bipartite Citation Graph -> Sufficiency Scorer -> Temporal Evolution FSM -> Conflict Engine

[ Tier 3: Brief Synthesis & Data Isolation ]
  Verified Claim Aggregator -> Brief Synthesizer -> Relational Database (SQLAlchemy) -> React Verification Dashboard
```

---

## 4.1 Tier 1: Local In-Process Audio Processing
Media files are decoded directly in memory using PyAV C-bindings, generating 16 kHz mono `float32` arrays in `[-1.0, 1.0]`. Audio energy checks reject silent or corrupted streams, and thread-safe singleton caching with `threading.Lock()` manages the local OpenAI Whisper model without duplicate CPU memory allocations.

---

## 4.2 Tier 2: Verification Graph & Temporal FSM
1. **Bipartite Citation Graph**: Extracted claims and verbatim segments form a bipartite graph connected by weighted citation edges.
2. **Sufficiency Scorer**: Evaluates token overlap, speaker alignment, and commitment strength:
   $$S_{\text{comp}} = 0.50 \cdot S_{\text{tok}} + 0.30 \cdot S_{\text{spk}} + 0.20 \cdot S_{\text{com}}$$
3. **Temporal Evolution FSM**: Tracks decision and deadline transitions across stages:
   $$\text{PROPOSAL} \longrightarrow \text{OBJECTION} \longrightarrow \text{MODIFICATION} \longrightarrow \text{FINAL\_DECISION}$$

---

## 4.3 Formal Pipeline Algorithms

### Algorithm 1: End-to-End Meeting-to-Brief Processing
```
INPUT:  File path F, file extension Ext, LLM provider Provider, force flag Force
OUTPUT: Verified Executive Brief Brief, Metrics M_eval, Persisted Record M_db

1. Validate File F (size > 0, size <= 250MB, valid container extension)
2. Compute FileHash = SHA256(bytes(F))
3. If (not Force) and DB.exists(file_hash == FileHash): Raise HTTP 409 Conflict
4. If Ext in MediaFormats:
      Audio = PyAV.decode_and_resample(F, rate=16000, channels=1, dtype=float32)
      RawText = Whisper.load_cached_singleton("tiny").transcribe(Audio)
   Else:
      RawText = ExtractDocumentText(F, Ext)
5. Segments, Speakers, Duration = ParseTranscriptToSegments(RawText)
6. CleanSegments = PreprocessAndClean(Segments)
7. Entities = Extract11ClassTaxonomy(CleanSegments, Provider)
8. GroundedDecisions = GroundClaimsWithEvidence(Entities.Decisions, CleanSegments)
9. GroundedActions = GroundClaimsWithEvidence(Entities.ActionItems, CleanSegments)
10. Evolutions = TrackTemporalEvolution(CleanSegments)
11. Conflicts = DetectAndResolveConflicts(CleanSegments, GroundedActions, Evolutions)
12. Brief = SynthesizeVerifiedBrief(CleanSegments, GroundedDecisions, GroundedActions, Conflicts)
13. PersistToDatabase(M_db)
14. Return Brief, M_eval, M_db
```

### Algorithm 2: Claim–Evidence Grounding & Citation Binding
```
INPUT:  List of candidate claims C = {c_1, ..., c_n}, Clean transcript segments S = {s_1, ..., s_m}
OUTPUT: Grounded claims G = {g_1, ..., g_n}

1. For each claim c in C:
      Candidates = []
      For each segment s in S:
         Overlap = |Tokens(c.text) ∩ Tokens(s.clean_text)| / |Tokens(c.text)|
         If Overlap >= 0.35:
            Candidates.append((s.segment_index, s.clean_text, Overlap))
      If Candidates is not empty:
         Sort Candidates descending by Overlap; Best = Candidates[0]
         g = { claim: c.text, speaker: c.speaker, quote: Best[1],
               evidence_ids: [m[0] for m in Candidates], status: "SUPPORTED" }
      Else:
         g = { claim: c.text, speaker: c.speaker, quote: "Evidence unavailable in verbatim transcript",
               evidence_ids: [], status: "UNSUPPORTED" }
      G.append(g)
2. Return G
```

### Algorithm 3: Temporal Decision Evolution FSM
```
INPUT:  Chronological transcript segments S = (s_1, ..., s_m)
OUTPUT: List of decision evolution lineages D_evo

1. Clusters = GroupBySubject(S)
2. For each Subject, SegmentCluster in Clusters:
      State = NULL; Stages = []
      For each segment s in SegmentCluster:
         If MatchesProposal(s): State = "PROPOSAL"; Stages.append(s, "PROPOSAL")
         Else If MatchesObjection(s): State = "OBJECTION"; Stages.append(s, "OBJECTION")
         Else If MatchesModification(s): State = "MODIFICATION"; Stages.append(s, "MODIFICATION")
         Else If MatchesFinalDecision(s): State = "FINAL_DECISION"; Stages.append(s, "FINAL_DECISION")
      If len(Stages) >= 2:
         D_evo.append({ subject: Subject, final_decision: Stages[-1].text,
                        status: (State == "FINAL_DECISION" ? "CONFIRMED" : "OPEN"), lineage: Stages })
3. Return D_evo
```

### Algorithm 4: Conflict Detection & Resolution
```
INPUT:  Claims C, Transcript segments S, Evolutions D_evo, A_evo
OUTPUT: List of detected conflicts Conflicts

1. For each pair of claims (c_i, c_j) sharing task or entity:
      If c_i.deadline != c_j.deadline:
         If ExistsConsensusStatement(t_k > t_j):
            Conflicts.append({ type: "DEADLINE_REVISED", status: "RESOLVED", resolved: c_k.deadline })
         Else:
            Conflicts.append({ type: "CONTRADICTORY_DEADLINES", status: "OPEN", claims: [c_i.id, c_j.id] })
2. Return Conflicts
```

### Algorithm 5: Evidence Sufficiency Scoring
```
INPUT:  Claim c, Matched transcript segment s
OUTPUT: Composite score S_comp in [0.0, 1.0]

1. S_tok = |Tokens(c.text) ∩ Tokens(s.clean_text)| / |Tokens(c.text)|
2. S_spk = (c.speaker == s.speaker ? 1.0 : (c.speaker in s.clean_text ? 0.85 : 0.60))
3. S_com = (MatchesStrongCommitment(s) ? 1.0 : (MatchesTentative(s) ? 0.70 : 0.50))
4. S_comp = min(1.0, max(0.0, round(0.50 * S_tok + 0.30 * S_spk + 0.20 * S_com, 2)))
5. Return S_comp
```
