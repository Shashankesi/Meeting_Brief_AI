import re
from typing import List, Dict, Any, Tuple
from .evidence_grounding import retrieve_best_evidence_segment, compute_token_overlap_score

def verify_extracted_claims(
    claims: List[Dict[str, Any]],
    segments: List[Dict[str, Any]]
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Performs claim-level evidence verification:
    1. Retrieves best matching candidate evidence span.
    2. Checks semantic & lexical overlap.
    3. Checks whether key entities, speaker attribution, and deadlines are preserved.
    4. Assigns:
       - Supported: Overlap >= 0.35 with preserved key entities & attribution.
       - Partially Supported: 0.15 <= Overlap < 0.35 or minor entity mismatch.
       - Unsupported (Potential Hallucination): Overlap < 0.15 with no grounding.
    
    Computes:
    - Unsupported Claim Rate = (Unsupported Claims / Total Claims) * 100
    - Evidence Coverage = (Claims with Valid Evidence / Total Claims) * 100
    """
    verifications = []
    supported_cnt = 0
    partially_cnt = 0
    unsupported_cnt = 0
    
    for item in claims:
        claim_text = item.get("text", "")
        cat = item.get("category", "general_claim")
        speaker = item.get("speaker")
        
        best_seg, sim = retrieve_best_evidence_segment(claim_text, segments, speaker)
        
        # Entity consistency checks
        entity_mismatch = False
        if best_seg:
            seg_text_lower = best_seg["clean_text"].lower()
            # If claim has a specific deadline (e.g., Friday, Monday), check if in seg_text
            m_dead = re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|eod)\b", claim_text.lower())
            if m_dead and m_dead.group(1) not in seg_text_lower:
                entity_mismatch = True
                
        if sim >= 0.35 and not entity_mismatch:
            status = "Supported"
            supported_cnt += 1
            notes = f"Verified with segment #{best_seg['segment_index']} (lexical alignment {round(sim*100)}%)."
            matched_ids = [best_seg["segment_index"]]
            matched_quote = best_seg["original_text"]
        elif sim >= 0.15 or (sim >= 0.35 and entity_mismatch):
            status = "Partially Supported"
            partially_cnt += 1
            notes = f"Partial semantic alignment with segment #{best_seg['segment_index']} (overlap {round(sim*100)}%)." if best_seg else "Partial match."
            matched_ids = [best_seg["segment_index"]] if best_seg else []
            matched_quote = best_seg["original_text"] if best_seg else None
        else:
            status = "Unsupported"
            unsupported_cnt += 1
            notes = "No verifiable evidence span found in transcript."
            matched_ids = []
            matched_quote = None
            
        verifications.append({
            "claim_text": claim_text,
            "category": cat,
            "support_status": status,
            "matched_segment_ids": matched_ids,
            "matched_quote": matched_quote,
            "similarity_score": round(sim, 3),
            "verification_notes": notes
        })
        
    total_claims = len(claims)
    unsupported_rate = round((unsupported_cnt / total_claims * 100.0), 2) if total_claims > 0 else 0.0
    evidence_coverage = round(((supported_cnt + partially_cnt) / total_claims * 100.0), 2) if total_claims > 0 else 0.0
    
    metrics = {
        "total_claims": total_claims,
        "supported_count": supported_cnt,
        "partially_supported_count": partially_cnt,
        "unsupported_count": unsupported_cnt,
        "hallucination_rate_percent": unsupported_rate,
        "unsupported_claim_rate_percent": unsupported_rate,
        "evidence_coverage_percent": evidence_coverage
    }
    
    return verifications, metrics
