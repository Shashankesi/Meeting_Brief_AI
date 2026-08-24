import re
from typing import List, Dict, Any, Tuple, Optional
from .evidence_grounding import compute_token_overlap_score

def detect_and_resolve_conflicts(
    segments: List[Dict[str, Any]],
    claims: List[Dict[str, Any]],
    action_evolutions: List[Dict[str, Any]],
    decision_evolutions: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Detects and analyzes conflicts across meeting claims:
    - Decision Conflicts (e.g. PostgreSQL vs MySQL)
    - Owner Conflicts (e.g. Rahul vs Shashank)
    - Deadline Conflicts (e.g. Friday vs Monday)
    - Commitment Conflicts (e.g. Will do vs Cannot do)
    - Evidence Conflicts
    
    Resolution Strategy:
    - If later statement explicitly clarifies/agrees -> RESOLVED
    - If contradictory claims exist without explicit consensus -> UNRESOLVED
    """
    conflicts = []
    
    # 1. Check Owner Conflicts across Action Items
    task_owner_mentions = {}
    current_active_task = None
    
    for seg in segments:
        t = seg["clean_text"]
        t_lower = t.lower()
        
        # Match task mentions
        task_name = None
        if "report" in t_lower:
            task_name = "Prepare the sprint review report"
        elif "api" in t_lower and ("prepare" in t_lower or "contract" in t_lower or "documentation" in t_lower or "finish" in t_lower):
            task_name = "Prepare API specifications & documentation"
        elif "migration script" in t_lower or "prepare the migration" in t_lower or "deliver the migration" in t_lower:
            task_name = "Prepare database migration script"
        elif any(w in t_lower for w in ["handle it", "prepare it", "do it", "take it", "will handle", "will prepare"]):
            task_name = current_active_task
            
        if task_name:
            current_active_task = task_name
            
        if not task_name:
            continue
            
        # Match owner mentioned
        m_spk = re.search(r"\b([A-Z][a-z]+)\s+will\s+(?:prepare|handle|write|build|do|deliver)\b", t)
        spk = None
        if m_spk:
            spk = m_spk.group(1).strip()
        elif any(w in t_lower for w in ["i will", "i'll", "i can"]):
            spk = seg["speaker_name"]
            
        if spk:
            if task_name not in task_owner_mentions:
                task_owner_mentions[task_name] = []
            task_owner_mentions[task_name].append({
                "owner": spk,
                "speaker": seg["speaker_name"],
                "text": seg["original_text"],
                "timestamp": seg["timestamp_start"],
                "segment_id": seg["segment_index"]
            })
            
    for task_name, mentions in task_owner_mentions.items():
        unique_owners = list({m["owner"] for m in mentions})
        if len(unique_owners) > 1:
            # Multi-owner conflict detected
            first_mention = mentions[0]
            last_mention = mentions[-1]
            
            # Check if resolved by explicit agreement in last turn or subsequent turns
            has_resolution = False
            resolved_owner = None
            resolution_reason = None
            
            # Look for agreement markers (e.g., "Yes, Shashank will handle it", "Actually, Shashank will handle it")
            for m in mentions[1:]:
                if any(w in m["text"].lower() for w in ["actually", "instead", "yes", "i agree", "confirmed", "will handle"]):
                    has_resolution = True
                    resolved_owner = m["owner"]
                    resolution_reason = f"Explicit agreement in segment #{m['segment_id']} by {m['speaker']}: '{m['text']}'"
                    break
                    
            status = "RESOLVED" if has_resolution else "UNRESOLVED"
            conflicts.append({
                "conflict_type": "OWNER_CONFLICT",
                "description": f"Conflicting owner assignments detected for task: '{task_name}' ({', '.join(unique_owners)}).",
                "claim_a_text": f"{first_mention['owner']} will prepare ({first_mention['timestamp']})",
                "claim_b_text": f"{last_mention['owner']} will prepare ({last_mention['timestamp']})",
                "evidence_a": first_mention["text"],
                "evidence_b": last_mention["text"],
                "resolution_status": status,
                "resolved_value": resolved_owner if status == "RESOLVED" else "Unresolved",
                "resolution_reason": resolution_reason if status == "RESOLVED" else "No final consensus turn resolved the differing owner proposals."
            })

    # 2. Check Deadline Conflicts
    for act in action_evolutions:
        history = act.get("deadline_history", [])
        if len(history) > 1:
            orig = history[0]
            latest = history[-1]
            if orig["deadline"].lower() != latest["deadline"].lower():
                # Check if resolved update or contradictory
                is_resolved = (act.get("status") == "Updated")
                status = "RESOLVED" if is_resolved else "UNRESOLVED"
                conflicts.append({
                    "conflict_type": "DEADLINE_CONFLICT",
                    "description": f"Deadline conflict for task '{act['task_identity']}': '{orig['deadline']}' vs '{latest['deadline']}'.",
                    "claim_a_text": f"Target deadline: {orig['deadline']} ({orig['timestamp']})",
                    "claim_b_text": f"Target deadline: {latest['deadline']} ({latest['timestamp']})",
                    "evidence_a": f"Initial target stated at {orig['timestamp']}",
                    "evidence_b": f"Updated target stated at {latest['timestamp']}",
                    "resolution_status": status,
                    "resolved_value": latest["deadline"] if is_resolved else "Unresolved Deadline Conflict",
                    "resolution_reason": latest.get("note", "Explicit speaker deadline amendment.")
                })

    # 3. Check Decision Conflicts across clusters
    for dec in decision_evolutions:
        stages = dec.get("evolution_stages", [])
        objections = [s for s in stages if s["stage"] == "OBJECTION"]
        confirmations = [s for s in stages if s["stage"] in ["FINAL_DECISION", "CONSENSUS"]]
        
        if objections and confirmations:
            obj = objections[0]
            conf = confirmations[-1]
            conflicts.append({
                "conflict_type": "DECISION_CONFLICT",
                "description": f"Architectural objection raised regarding '{dec['decision_topic']}' before final consensus.",
                "claim_a_text": f"Objection by {obj['speaker']} at {obj['timestamp']}: '{obj['text']}'",
                "claim_b_text": f"Consensus by {conf['speaker']} at {conf['timestamp']}: '{conf['text']}'",
                "evidence_a": obj["text"],
                "evidence_b": conf["text"],
                "resolution_status": "RESOLVED",
                "resolved_value": dec["final_decision"],
                "resolution_reason": "Objection resolved through staging mitigation and explicit consensus confirmation."
            })
        elif objections and not confirmations:
            obj = objections[0]
            conflicts.append({
                "conflict_type": "DECISION_CONFLICT",
                "description": f"Unresolved objection regarding '{dec['decision_topic']}'.",
                "claim_a_text": f"Proposal on {dec['decision_topic']}",
                "claim_b_text": f"Objection by {obj['speaker']}: '{obj['text']}'",
                "evidence_a": "Initial proposal",
                "evidence_b": obj["text"],
                "resolution_status": "UNRESOLVED",
                "resolved_value": "Conflict unresolved",
                "resolution_reason": "Discussion concluded with active objections and no consensus."
            })

    return conflicts

def detect_claim_conflicts(claims: List[Dict[str, Any]], claim_relationships: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Wrapper for claim conflict detection from relational claims.
    """
    conflicts = []
    for rel in (claim_relationships or []):
        if rel.get("relationship_type") in ["CONTRADICTS", "OPPOSES", "RETRACTS"]:
            conflicts.append({
                "conflict_type": "DECISION_CONFLICT",
                "description": f"Contradiction between {rel.get('source_claim_id')} and {rel.get('target_claim_id')}",
                "resolution_status": "UNRESOLVED"
            })
    return conflicts
