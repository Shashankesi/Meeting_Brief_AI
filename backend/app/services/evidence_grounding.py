import re
from typing import List, Dict, Any, Optional, Tuple

def compute_token_overlap_score(query: str, target: str) -> float:
    """
    Computes token-level Jaccard similarity and n-gram overlap between query and target.
    """
    def tokenize(text: str) -> set:
        tokens = re.findall(r"\b\w{3,}\b", text.lower())
        # Filter common stopwords
        stopwords = {"the", "and", "that", "this", "with", "for", "are", "was", "were", "will", "have", "been", "from"}
        return set(t for t in tokens if t not in stopwords)
        
    set1 = tokenize(query)
    set2 = tokenize(target)
    if not set1 or not set2:
        return 0.0
        
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    jaccard = intersection / union if union > 0 else 0.0
    
    # Check for direct phrase containment
    q_clean = " ".join(query.lower().split()[:6])
    containment_bonus = 0.4 if q_clean in target.lower() else 0.0
    
    return min(1.0, jaccard * 1.5 + containment_bonus)

def retrieve_best_evidence_segment(
    claim_text: str,
    segments: List[Dict[str, Any]],
    speaker_hint: Optional[str] = None
) -> Tuple[Optional[Dict[str, Any]], float]:
    """
    Finds the most relevant segment from the transcript for a given claim.
    """
    if not segments:
        return None, 0.0
        
    best_segment = None
    best_score = -1.0
    
    for seg in segments:
        text = seg["clean_text"]
        score = compute_token_overlap_score(claim_text, text)
        
        # Speaker consistency bonus
        if speaker_hint and seg["speaker_name"].lower() == speaker_hint.lower():
            score += 0.15
            
        if score > best_score:
            best_score = score
            best_segment = seg
            
    return best_segment, min(1.0, max(0.0, best_score))

def ground_claims_with_evidence(
    items: List[Dict[str, Any]],
    segments: List[Dict[str, Any]],
    category: str = "action_item"
) -> List[Dict[str, Any]]:
    """
    Attaches verified evidence references to extracted items.
    """
    grounded_items = []
    for item in items:
        item_copy = dict(item)
        target_text = item.get("task") or item.get("decision") or item.get("risk") or item.get("question") or item.get("issue") or ""
        speaker = item.get("owner") or item.get("speaker_name") or item.get("mentioned_by")
        
        # If evidence_segment_ids is empty or missing, retrieve
        if not item_copy.get("evidence_segment_ids"):
            best_seg, sim = retrieve_best_evidence_segment(target_text, segments, speaker)
            if best_seg and sim >= 0.15:
                item_copy["evidence_segment_ids"] = [best_seg["segment_index"]]
                item_copy["evidence_quote"] = best_seg["original_text"]
                if not item_copy.get("timestamp_start"):
                    item_copy["timestamp_start"] = best_seg["timestamp_start"]
                    item_copy["timestamp_end"] = best_seg["timestamp_end"]
            else:
                item_copy["evidence_segment_ids"] = []
                item_copy["evidence_quote"] = None
                
        grounded_items.append(item_copy)
    return grounded_items
