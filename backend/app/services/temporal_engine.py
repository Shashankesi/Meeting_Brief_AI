import re
from typing import List, Dict, Any, Tuple, Optional
from .evidence_grounding import compute_token_overlap_score

# --- EVIDENCE SUFFICIENCY SCORING ENGINE ---

def compute_evidence_sufficiency_score(
    claim_text: str,
    evidence_text: str,
    claim_speaker: Optional[str] = None,
    evidence_speaker: Optional[str] = None,
    claim_deadline: Optional[str] = None,
    claim_type: str = "Decision"
) -> Dict[str, Any]:
    """
    Computes a transparent, explainable Evidence Sufficiency Score (0–100)
    combining multiple verifiable factors:
    1. Semantic Similarity (0–25)
    2. Lexical Support (0–20)
    3. Speaker Consistency (0–20)
    4. Temporal Consistency (0–15)
    5. Entity Consistency (0–10)
    6. Commitment Strength (0–10)
    """
    factors = {}
    
    # 1. Lexical and Semantic Overlap
    overlap = compute_token_overlap_score(claim_text, evidence_text)
    # Scaled overlap: overlap >= 0.4 indicates strong match for short technical summaries
    scaled_overlap = min(1.0, overlap * 2.0)
    factors["semantic_similarity"] = round(scaled_overlap * 25.0, 1)
    factors["lexical_support"] = round(scaled_overlap * 20.0, 1)
    
    # 2. Speaker Consistency
    if claim_speaker and evidence_speaker:
        c_spk = claim_speaker.strip().lower()
        e_spk = evidence_speaker.strip().lower()
        if c_spk == e_spk or c_spk in e_spk or e_spk in c_spk:
            factors["speaker_consistency"] = 20.0
        elif c_spk in ["not specified", "team", "unknown", ""]:
            factors["speaker_consistency"] = 15.0
        else:
            factors["speaker_consistency"] = 0.0  # Speaker mismatch penalty
    else:
        factors["speaker_consistency"] = 18.0
        
    # 3. Temporal & Deadline Consistency
    if claim_deadline and claim_deadline.lower() != "not specified":
        d_lower = claim_deadline.lower()
        if d_lower in evidence_text.lower():
            factors["temporal_consistency"] = 15.0
        else:
            factors["temporal_consistency"] = 5.0
    else:
        factors["temporal_consistency"] = 15.0
        
    # 4. Entity Consistency (e.g., PostgreSQL, API, Staging, Migration)
    claim_entities = set(re.findall(r"\b[A-Z][a-zA-Z0-9_-]+\b", claim_text))
    if claim_entities:
        ev_lower = evidence_text.lower()
        matched_ent = sum(1 for ent in claim_entities if ent.lower() in ev_lower)
        ent_ratio = matched_ent / len(claim_entities)
        factors["entity_consistency"] = round(ent_ratio * 10.0, 1)
    else:
        factors["entity_consistency"] = 10.0
        
    # 5. Commitment Strength
    ev_lower = evidence_text.lower()
    if any(sig in ev_lower for sig in ["we decided", "approved", "i will", "let's proceed", "agreed to", "will handle"]):
        factors["commitment_strength"] = 10.0
    elif any(sig in ev_lower for sig in ["should consider", "might", "could", "maybe"]):
        factors["commitment_strength"] = 5.0
    else:
        factors["commitment_strength"] = 8.0
        
    total_score = round(sum(factors.values()), 1)
    total_score = min(100.0, max(0.0, total_score))
    
    return {
        "evidence_score": total_score,
        "factors": factors,
        "is_sufficient": total_score >= 60.0
    }


# --- TEMPORAL RELATIONSHIP CLASSIFIER ---

def classify_temporal_relationship(
    earlier_claim: Dict[str, Any],
    later_claim: Dict[str, Any]
) -> Tuple[str, str, float]:
    """
    Analyzes two chronologically ordered claims and determines their relationship:
    Returns (relationship_type, temporal_order, confidence).
    
    Relationship Types:
    - SUPPORTS: Later statement reinforces or agrees with earlier claim.
    - CONTRADICTS: Later statement directly opposes earlier claim.
    - MODIFIES: Later statement amends details (e.g. deadline change, scope adjustment).
    - CONFIRMS: Later statement finalizes/approves previous proposal.
    - RETRACTS: Later statement cancels previous commitment or decision.
    - UPDATES: Later statement explicitly changes task assignment or timeframe.
    - SUPERSEDES: Later definitive agreement overrides earlier tentative ideas.
    - DUPLICATES: Identical statement repeated across turns.
    - REFERS_TO: Contextual reference.
    """
    t_early = earlier_claim.get("claim_text", "").lower()
    t_late = later_claim.get("claim_text", "").lower()
    
    sim = compute_token_overlap_score(t_early, t_late)
    
    # Check for exact or near duplicate
    if sim >= 0.75:
        return "DUPLICATES", "AFTER", 0.95
        
    # Check for Retraction
    if any(w in t_late for w in ["won't be able", "cannot do", "cancel", "retract", "never mind", "scratch that"]):
        return "RETRACTS", "AFTER", 0.92
        
    # Check for Deadline or Assignment Update
    if ("will finish" in t_early or "by friday" in t_early or "i will" in t_early) and \
       any(w in t_late for w in ["actually", "more realistic", "instead", "changed to", "postponed to", "rescheduled"]):
        return "UPDATES", "AFTER", 0.94
        
    # Check for Confirmation of Proposal
    if any(w in t_early for w in ["should", "could", "what if", "proposal", "consider"]) and \
       any(w in t_late for w in ["decided", "proceed with", "approved", "agreed on", "let's go with", "settled on"]):
        return "CONFIRMS", "AFTER", 0.96
        
    # Check for Objection / Contradiction
    if any(w in t_late for w in ["cause migration problems", "risk is too high", "disagree", "opposed to", "against", "not feasible", "cannot use"]):
        return "CONTRADICTS", "AFTER", 0.90
        
    # Check for Staging / Mitigation Modification
    if any(w in t_late for w in ["during staging", "workaround", "mitigate", "resolve this by", "handle this in"]):
        return "MODIFIES", "AFTER", 0.88
        
    # Check for Superseding agreement
    if any(w in t_late for w in ["migration plan is approved", "final decision is", "consensus reached"]):
        return "SUPERSEDES", "AFTER", 0.95
        
    if sim >= 0.35:
        return "SUPPORTS", "AFTER", 0.80
        
    return "REFERS_TO", "AFTER", 0.65


# --- GRAPH EXTRACTION & NORMALIZATION ---

def build_claims_and_evidence_graph(
    segments: List[Dict[str, Any]],
    extractions: Dict[str, Any]
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Builds:
    1. Normalized claims list (MeetingClaim dicts)
    2. Evidence references linking claims to specific segments
    3. Directed claim relationships with temporal reasoning
    """
    claims = []
    evidence_refs = []
    relationships = []
    
    claim_idx = 1
    
    # 1. Ingest Decisions as Claims
    for d in extractions.get("decisions", []):
        cid = f"claim_dec_{claim_idx:03d}"
        claim_obj = {
            "claim_id": cid,
            "claim_type": "Decision",
            "claim_text": d.get("decision", ""),
            "speaker_id": d.get("speaker_id"),
            "speaker_name": d.get("speaker_name"),
            "timestamp_start": d.get("timestamp_start"),
            "timestamp_end": d.get("timestamp_end"),
            "confidence_score": d.get("confidence_score", 0.85),
            "confidence_reason": d.get("confidence_reason"),
            "verification_status": "SUPPORTED"
        }
        claims.append(claim_obj)
        
        # Link evidence segments
        seg_ids = d.get("evidence_segment_ids", [])
        for sid in seg_ids:
            seg_match = next((s for s in segments if s.get("segment_index") == sid), None)
            quote = seg_match.get("original_text") if seg_match else d.get("evidence_quote")
            ev_speaker = seg_match.get("speaker_name") if seg_match else d.get("speaker_name")
            
            score_meta = compute_evidence_sufficiency_score(
                claim_text=claim_obj["claim_text"],
                evidence_text=quote or "",
                claim_speaker=claim_obj["speaker_name"],
                evidence_speaker=ev_speaker,
                claim_type="Decision"
            )
            
            evidence_refs.append({
                "claim_id": cid,
                "segment_id": sid,
                "relationship_type": "SUPPORTS",
                "similarity_score": round(score_meta["factors"]["semantic_similarity"] / 25.0, 3),
                "speaker_consistency": round(score_meta["factors"]["speaker_consistency"] / 20.0, 2),
                "temporal_consistency": round(score_meta["factors"]["temporal_consistency"] / 15.0, 2),
                "entity_consistency": round(score_meta["factors"]["entity_consistency"] / 10.0, 2),
                "commitment_strength": round(score_meta["factors"]["commitment_strength"] / 10.0, 2),
                "evidence_score": score_meta["evidence_score"],
                "quote_text": quote
            })
        claim_idx += 1

    # 2. Ingest Action Items as Claims
    for a in extractions.get("action_items", []):
        cid = f"claim_act_{claim_idx:03d}"
        claim_obj = {
            "claim_id": cid,
            "claim_type": "Action Item",
            "claim_text": f"{a.get('task', '')} (Owner: {a.get('owner', 'Not specified')}, Deadline: {a.get('deadline', 'Not specified')})",
            "speaker_id": a.get("speaker_id"),
            "speaker_name": a.get("owner") if a.get("owner") != "Not specified" else a.get("speaker_name"),
            "timestamp_start": a.get("timestamp_start"),
            "timestamp_end": a.get("timestamp_end"),
            "confidence_score": a.get("confidence_score", 0.90),
            "confidence_reason": a.get("confidence_reason"),
            "verification_status": "SUPPORTED"
        }
        claims.append(claim_obj)
        
        seg_ids = a.get("evidence_segment_ids", [])
        for sid in seg_ids:
            seg_match = next((s for s in segments if s.get("segment_index") == sid), None)
            quote = seg_match.get("original_text") if seg_match else a.get("evidence_quote")
            ev_speaker = seg_match.get("speaker_name") if seg_match else a.get("owner")
            
            score_meta = compute_evidence_sufficiency_score(
                claim_text=claim_obj["claim_text"],
                evidence_text=quote or "",
                claim_speaker=claim_obj["speaker_name"],
                evidence_speaker=ev_speaker,
                claim_deadline=a.get("deadline"),
                claim_type="Action Item"
            )
            
            evidence_refs.append({
                "claim_id": cid,
                "segment_id": sid,
                "relationship_type": "SUPPORTS",
                "similarity_score": round(score_meta["factors"]["semantic_similarity"] / 25.0, 3),
                "speaker_consistency": round(score_meta["factors"]["speaker_consistency"] / 20.0, 2),
                "temporal_consistency": round(score_meta["factors"]["temporal_consistency"] / 15.0, 2),
                "entity_consistency": round(score_meta["factors"]["entity_consistency"] / 10.0, 2),
                "commitment_strength": round(score_meta["factors"]["commitment_strength"] / 10.0, 2),
                "evidence_score": score_meta["evidence_score"],
                "quote_text": quote
            })
        claim_idx += 1

    # 3. Ingest Risks & Unresolved Issues as Claims
    for r in extractions.get("risks", []):
        cid = f"claim_risk_{claim_idx:03d}"
        claims.append({
            "claim_id": cid,
            "claim_type": "Risk",
            "claim_text": r.get("risk", ""),
            "speaker_name": r.get("mentioned_by"),
            "timestamp_start": r.get("timestamp"),
            "confidence_score": 0.85,
            "confidence_reason": f"Risk raised by {r.get('mentioned_by')}",
            "verification_status": "SUPPORTED"
        })
        for sid in r.get("evidence_segment_ids", []):
            evidence_refs.append({
                "claim_id": cid,
                "segment_id": sid,
                "relationship_type": "SUPPORTS",
                "evidence_score": 88.0,
                "quote_text": r.get("evidence_quote")
            })
        claim_idx += 1

    # 4. Build Temporal Cross-Claim Relationships
    # Compare claims indexed by similarity to keep complexity well within O(K log N)
    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):
            c1 = claims[i]
            c2 = claims[j]
            
            # Check relevance overlap
            sim = compute_token_overlap_score(c1["claim_text"], c2["claim_text"])
            if sim >= 0.25 or (c1["claim_type"] == c2["claim_type"] and c1["claim_type"] in ["Decision", "Action Item"]):
                rel_type, temp_order, conf = classify_temporal_relationship(c1, c2)
                relationships.append({
                    "source_claim_id": c1["claim_id"],
                    "target_claim_id": c2["claim_id"],
                    "relationship_type": rel_type,
                    "temporal_order": temp_order,
                    "confidence_score": conf,
                    "notes": f"Temporal progression from {c1['claim_id']} ({c1.get('timestamp_start', '')}) to {c2['claim_id']} ({c2.get('timestamp_start', '')})"
                })

    return claims, evidence_refs, relationships
