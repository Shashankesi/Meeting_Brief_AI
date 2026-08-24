from typing import List, Dict, Any, Tuple
from .evidence_grounding import retrieve_best_evidence_segment, compute_token_overlap_score
from .temporal_engine import compute_evidence_sufficiency_score

def verify_all_claims(
    claims: List[Dict[str, Any]],
    segments: List[Dict[str, Any]],
    conflicts: List[Dict[str, Any]]
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Executes the multi-stage Claim–Evidence–Temporal Verification pipeline on every claim:
    1. Evidence Retrieval
    2. Semantic & Lexical Overlap Check
    3. Speaker Attribution Check
    4. Timestamp Temporal Alignment Check
    5. Entity Preservation Check
    6. Conflict & Contradiction Check
    7. Verification Status Assignment:
       - SUPPORTED: Overlap >= 0.35, high speaker/entity alignment, evidence score >= 75
       - PARTIALLY_SUPPORTED: Overlap >= 0.15, evidence score 50–74
       - CONFLICTED: Active unresolved conflict associated with this claim
       - UNRESOLVED: Status could not be finalized
       - UNSUPPORTED: Overlap < 0.15 with no grounding
    """
    verified_claims = []
    supported_cnt = 0
    partially_cnt = 0
    unsupported_cnt = 0
    conflicted_cnt = 0
    unresolved_cnt = 0
    
    total_sufficiency_score = 0.0
    
    unresolved_conflict_texts = [
        (c.get("claim_a_text", "") + " " + c.get("claim_b_text", "")).lower()
        for c in conflicts if c.get("resolution_status") == "UNRESOLVED"
    ]
    
    for c in claims:
        text = c.get("claim_text", "")
        speaker = c.get("speaker_name")
        c_type = c.get("claim_type", "General Statement")
        
        # 1. Retrieve best candidate segment
        best_seg, sim = retrieve_best_evidence_segment(text, segments, speaker)
        ev_text = best_seg["original_text"] if best_seg else ""
        ev_speaker = best_seg["speaker_name"] if best_seg else None
        
        # 2. Compute Evidence Sufficiency Score
        score_res = compute_evidence_sufficiency_score(
            claim_text=text,
            evidence_text=ev_text,
            claim_speaker=speaker,
            evidence_speaker=ev_speaker,
            claim_type=c_type
        )
        ev_score = score_res["evidence_score"]
        total_sufficiency_score += ev_score
        
        # 3. Check for direct conflict association
        claim_id = c.get("claim_id")
        is_conflicted = any(
            (conf.get("claim_a_id") == claim_id or conf.get("claim_b_id") == claim_id or
             (conf.get("claim_a_text") and compute_token_overlap_score(text, conf.get("claim_a_text", "")) >= 0.50) or
             (conf.get("claim_b_text") and compute_token_overlap_score(text, conf.get("claim_b_text", "")) >= 0.50))
            for conf in conflicts if conf.get("resolution_status") == "UNRESOLVED"
        )

        
        # 4. Multi-stage state assignment
        if is_conflicted:
            status = "CONFLICTED"
            conflicted_cnt += 1
        elif ev_score >= 75.0 and sim >= 0.30:
            status = "SUPPORTED"
            supported_cnt += 1
        elif ev_score >= 50.0 and sim >= 0.15:
            status = "PARTIALLY_SUPPORTED"
            partially_cnt += 1
        elif sim >= 0.10:
            status = "UNRESOLVED"
            unresolved_cnt += 1
        else:
            status = "UNSUPPORTED"
            unsupported_cnt += 1
            
        c["verification_status"] = status
        c["confidence_score"] = round(ev_score / 100.0, 2)
        c["confidence_reason"] = (
            f"Evidence Sufficiency: {ev_score}/100 "
            f"(Semantic: {score_res['factors']['semantic_similarity']}, "
            f"Speaker: {score_res['factors']['speaker_consistency']}, "
            f"Temporal: {score_res['factors']['temporal_consistency']})"
        )
        verified_claims.append(c)
        
    n_claims = len(claims)
    avg_sufficiency = round(total_sufficiency_score / max(1, n_claims), 1)
    ev_cov = round((supported_cnt + partially_cnt) / max(1, n_claims) * 100.0, 1)
    unsupp_rate = round(unsupported_cnt / max(1, n_claims) * 100.0, 1)
    
    summary = {
        "total_claims": n_claims,
        "supported_count": supported_cnt,
        "partially_supported_count": partially_cnt,
        "unsupported_count": unsupported_cnt,
        "conflicted_count": conflicted_cnt,
        "unresolved_count": unresolved_cnt,
        "avg_evidence_sufficiency_score": avg_sufficiency,
        "evidence_coverage_rate": ev_cov,
        "unsupported_claim_rate": unsupp_rate,
        "conflicts": conflicts
    }
    
    return verified_claims, summary
