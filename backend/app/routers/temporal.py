from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import (
    Meeting,
    MeetingClaim,
    EvidenceReference,
    ClaimRelationship,
    ClaimConflict,
    DecisionEvolution,
    ActionEvolution
)
from ..schemas import (
    MeetingClaimOut,
    ClaimRelationshipOut,
    ClaimConflictOut,
    DecisionEvolutionOut,
    ActionEvolutionOut,
    EvidenceGraphOut,
    VerificationSummaryOut
)

router = APIRouter(prefix="/meetings/{meeting_id}", tags=["Claim-Evidence-Temporal Verification"])

@router.get("/claims", response_model=List[MeetingClaimOut])
def list_claims(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.claims

@router.get("/claims/{claim_id}", response_model=MeetingClaimOut)
def get_claim(meeting_id: int, claim_id: str, db: Session = Depends(get_db)):
    claim = db.query(MeetingClaim).filter(
        MeetingClaim.meeting_id == meeting_id,
        MeetingClaim.claim_id == claim_id
    ).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return claim

@router.get("/claim-relationships", response_model=List[ClaimRelationshipOut])
def list_claim_relationships(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.claim_relationships

@router.get("/conflicts", response_model=List[ClaimConflictOut])
def list_conflicts(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.conflicts

@router.get("/decision-evolution", response_model=List[DecisionEvolutionOut])
def list_decision_evolution(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.decision_evolutions

@router.get("/action-evolution", response_model=List[ActionEvolutionOut])
def list_action_evolution(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.action_evolutions

@router.get("/evidence-graph", response_model=EvidenceGraphOut)
def get_evidence_graph(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    nodes = []
    edges = []
    
    # 1. Add Claim Nodes
    for c in meeting.claims:
        nodes.append({
            "id": c.claim_id,
            "label": f"[{c.claim_type}] {c.claim_text[:40]}...",
            "type": "claim",
            "data": {
                "claim_id": c.claim_id,
                "claim_type": c.claim_type,
                "claim_text": c.claim_text,
                "speaker_name": c.speaker_name,
                "timestamp_start": c.timestamp_start,
                "confidence_score": c.confidence_score,
                "verification_status": c.verification_status
            }
        })
        
    # 2. Add Segment Nodes & Evidence Edges
    for ref in meeting.evidence_references:
        seg_id = f"seg_{ref.segment_id}"
        if not any(n["id"] == seg_id for n in nodes):
            seg_match = next((s for s in meeting.segments if s.segment_index == ref.segment_id), None)
            nodes.append({
                "id": seg_id,
                "label": f"Turn #{ref.segment_id} ({seg_match.speaker_name if seg_match else 'Speaker'})",
                "type": "segment",
                "data": {
                    "segment_index": ref.segment_id,
                    "speaker_name": seg_match.speaker_name if seg_match else "Speaker",
                    "timestamp": seg_match.timestamp_start if seg_match else "00:00:00",
                    "quote_text": ref.quote_text
                }
            })
            
        claim_match = next((c for c in meeting.claims if c.id == ref.claim_id), None)
        c_node_id = claim_match.claim_id if claim_match else f"claim_id_{ref.claim_id}"
        
        edges.append({
            "id": f"edge_ev_{ref.id}",
            "source": c_node_id,
            "target": seg_id,
            "relationship": ref.relationship_type,
            "score": ref.evidence_score
        })
        
    # 3. Add Claim-to-Claim Temporal Edges
    for rel in meeting.claim_relationships:
        edges.append({
            "id": f"edge_rel_{rel.id}",
            "source": rel.source_claim_id,
            "target": rel.target_claim_id,
            "relationship": rel.relationship_type,
            "score": round(rel.confidence_score * 100, 1)
        })
        
    return {
        "nodes": nodes,
        "edges": edges,
        "claims_count": len(meeting.claims),
        "segments_count": len(meeting.segments),
        "relationships_count": len(edges)
    }

@router.get("/verification-summary", response_model=VerificationSummaryOut)
def get_verification_summary(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    claims = meeting.claims
    n_claims = len(claims)
    
    supp = sum(1 for c in claims if c.verification_status == "SUPPORTED")
    part = sum(1 for c in claims if c.verification_status == "PARTIALLY_SUPPORTED")
    unsupp = sum(1 for c in claims if c.verification_status == "UNSUPPORTED")
    conf = sum(1 for c in claims if c.verification_status == "CONFLICTED")
    unres = sum(1 for c in claims if c.verification_status == "UNRESOLVED")
    
    avg_score = 0.0
    if meeting.evidence_references:
        avg_score = round(sum(r.evidence_score for r in meeting.evidence_references) / len(meeting.evidence_references), 1)
    elif n_claims > 0:
        avg_score = round(sum(c.confidence_score * 100 for c in claims) / n_claims, 1)
        
    ev_cov = round((supp + part) / max(1, n_claims) * 100.0, 1)
    unsupp_rate = round(unsupp / max(1, n_claims) * 100.0, 1)
    
    return {
        "total_claims": n_claims,
        "supported_count": supp,
        "partially_supported_count": part,
        "unsupported_count": unsupp,
        "conflicted_count": conf,
        "unresolved_count": unres,
        "avg_evidence_sufficiency_score": avg_score,
        "evidence_coverage_rate": ev_cov,
        "unsupported_claim_rate": unsupp_rate,
        "conflicts": meeting.conflicts
    }

@router.get("/reports/patent-doc", response_class=PlainTextResponse)
def get_patent_invention_doc(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    m_id = meeting.id
    m_title = meeting.title
    
    doc = f"""# POTENTIAL INVENTION DOCUMENTATION
**Title**: Claim–Evidence–Temporal Verification Mechanism for Verifiable Audio Meeting Summarization and Evolution Tracking
**Corpus Target**: {m_title} (Meeting ID: {m_id})
**Status**: Research Invention Disclosure / Pre-Filing Technical Architecture

---

## 1. Field of the Invention
The present technical architecture relates to conversational AI, speech processing, and automated information extraction, specifically providing a temporal, speaker-aware, evidence-grounded framework for representing, tracking, and verifying claims and their evolution across multi-speaker audio meetings.

## 2. Background & Deficiencies of Existing Systems
Conventional LLM summarization pipelines process transcripts directly via monolithic prompts (Transcript → LLM → Summary). Such systems suffer from:
1. Lack of traceability: Output claims cannot be verified against specific timestamped utterances.
2. Temporal blindness: Later amendments (e.g. deadline rescheduled from Friday to Monday) are frequently ignored or hallucinated as separate conflicting action items.
3. Silent conflict resolution: Conflicting statements are arbitrarily chosen by the language model without notifying stakeholders.

## 3. Implemented Technical Architecture
The disclosed system implements a multi-stage deterministic verification and graph reasoning pipeline:
```text
Meeting Audio
      ↓
Whisper / PyAV Audio Transcoding (16 kHz mono)
      ↓
Speaker Diarization & Non-Destructive Preprocessing
      ↓
Claim Extraction (11-Class Taxonomy)
      ↓
Claim–Evidence Relational Graph
      ↓
Temporal Relationship Analysis (SUPPORTS, CONTRADICTS, MODIFIES, CONFIRMS, SUPERSEDES)
      ↓
Decision Lifecycle Evolution (Proposal → Objection → Staging Modification → Consensus → Final Decision)
      ↓
Action Item Evolution (Initial Target → Amendment History → Current Deadline)
      ↓
Deterministic Conflict Detection & Resolution
      ↓
Evidence Sufficiency Scoring (0–100 Multi-Factor Verification)
      ↓
Verified Meeting Brief Synthesis
```

## 4. Specific Technical Components
### A. Decision Lifecycle Engine
Tracks proposal, objection, modification, consensus, and final confirmation turns. Merges multi-turn debate on a subject into a single logical decision entity with full lineage.

### B. Action History Tracking
Maintains chronological deadline and owner histories. Explicitly flags status as `Updated`, `Assigned`, or `Unresolved Conflict`.

### C. Evidence Sufficiency Score
A normalized 0–100 metric calculated via deterministic scoring:
- Semantic Similarity ($W=25$)
- Lexical Support ($W=20$)
- Speaker Attribution Consistency ($W=20$)
- Temporal Consistency ($W=15$)
- Entity Consistency ($W=10$)
- Commitment Strength ($W=10$)

### D. Conflict Resolution Strategy
Identifies Owner, Deadline, Decision, and Commitment conflicts. Preserves unresolved conflicts with explicit `UNRESOLVED` state rather than fabricating resolutions.

## 5. Empirical Performance on Target Corpus
- Total Extracted Claims: {len(meeting.claims)}
- Active Conflicts Detected: {len(meeting.conflicts)}
- Tracked Decision Lifecycles: {len(meeting.decision_evolutions)}
- Tracked Action Histories: {len(meeting.action_evolutions)}
- Evidence Coverage Rate: {meeting.evidence_coverage_rate}%
- Unsupported Claim Rate: {meeting.unsupported_claim_rate}%

---
*Note: This document details the concrete implemented system architecture for technical disclosure and prior-art analysis.*
"""
    return doc
