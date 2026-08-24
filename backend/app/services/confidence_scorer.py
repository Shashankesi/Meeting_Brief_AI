import re
from typing import Dict, Any, Tuple

def compute_evidence_confidence_score(
    item: Dict[str, Any],
    has_evidence_quote: bool = True,
    lexical_similarity: float = 0.8
) -> Tuple[float, str]:
    """
    Computes a transparent, explainable Evidence Confidence Score for extracted decisions & action items.
    Returns (confidence_score, confidence_reason).
    """
    score = 0.40  # Base prior
    reasons = []
    
    owner = item.get("owner") or item.get("speaker_name")
    deadline = item.get("deadline")
    evidence_ids = item.get("evidence_segment_ids", [])
    
    # 1. Speaker Attribution Clarity
    if owner and owner.strip() not in ["Not specified", "Assigned Team Member", "None", ""]:
        score += 0.20
        reasons.append(f"Explicit speaker attribution to '{owner}'")
    else:
        reasons.append("Implicit or unassigned ownership")
        
    # 2. Temporal Grounding / Explicit Deadline
    if deadline and deadline.strip() not in ["Not specified", "None", ""]:
        score += 0.15
        reasons.append(f"Explicit deadline identified ('{deadline}')")
        
    # 3. Direct Transcript Evidence Link
    if evidence_ids and len(evidence_ids) > 0:
        score += 0.15
        reasons.append(f"Grounded in transcript segment #{evidence_ids[0]}")
    elif has_evidence_quote:
        score += 0.10
        reasons.append("Supported by verbatim quote")
    else:
        score -= 0.15
        reasons.append("Lacks direct segment citation")
        
    # 4. Lexical overlap strength
    if lexical_similarity >= 0.6:
        score += 0.10
        reasons.append("High lexical alignment with source utterance")
    elif lexical_similarity >= 0.3:
        score += 0.05
        reasons.append("Moderate lexical alignment with source utterance")
        
    # Clamp between 0.30 and 0.98
    final_score = round(min(0.98, max(0.30, score)), 2)
    reason_str = " • ".join(reasons)
    
    return final_score, reason_str
