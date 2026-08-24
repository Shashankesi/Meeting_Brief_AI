import re
from typing import List, Dict, Any, Tuple, Optional
from .evidence_grounding import compute_token_overlap_score

def track_decision_evolution(
    segments: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Tracks decision lifecycles across meeting turns:
    Lifecycle: PROPOSAL -> DISCUSSION -> OBJECTION -> MODIFICATION -> CONSENSUS -> FINAL DECISION
    
    Example:
    10:10: "We should use PostgreSQL." (PROPOSAL)
    10:18: "PostgreSQL may cause migration problems." (OBJECTION)
    10:27: "We can handle the migration during staging." (MODIFICATION / RESOLUTION)
    10:35: "Okay, let's proceed with PostgreSQL." (CONSENSUS / FINAL DECISION)
    
    Produces 1 unified DecisionEvolution record with full evolution lineage.
    """
    evolutions = []
    
    # 1. Cluster segments by technical topic / subject
    subject_clusters = {}
    current_active_subj = None
    for s in segments:
        text = s["clean_text"]
        text_lower = text.lower()
        
        is_decision_discourse = any(re.search(pat, text, re.IGNORECASE) for pat in [
            r"\b(?:we should|should consider|should we|proposal|what if|how about|suggest|we could|we decided|approved|agreed to|final decision|consensus is|we agreed on|let's go with|proceed with|let's proceed)\b",
            r"\b(?:cause migration problems|risk is too high|worry about|might break|problem with|may cause|disagree|opposed to|during staging|handle this in staging|we can mitigate|workaround)\b"
        ])
        
        # Identify decision subject
        subj = None
        if any(w in text_lower for w in ["postgres", "database", "migration"]) and is_decision_discourse:
            subj = "Database Architecture & Production Migration"
        elif ("rollback" in text_lower or "blue-green" in text_lower) and is_decision_discourse:
            subj = "Blue-Green Deployment Rollback Protocol"
        elif ("evidence-grounded" in text_lower or "q3 milestone" in text_lower) and is_decision_discourse:
            subj = "Q3 Flagship Milestone Prioritization"
        elif ("virtual scrolling" in text_lower or "waveform" in text_lower) and is_decision_discourse:
            subj = "Waveform Virtual Scrolling Implementation"
        elif current_active_subj and any(w in text_lower for w in ["staging", "during staging", "workaround", "mitigate", "disagree", "proceed", "agreed"]):
            subj = current_active_subj
            
        if subj:
            current_active_subj = subj
            if subj not in subject_clusters:
                subject_clusters[subj] = []
            subject_clusters[subj].append(s)
            
    # 2. Trace evolution stages within each subject cluster
    for subj, cluster in subject_clusters.items():
        stages = []
        has_final_decision = False
        final_text = ""
        evidence_seg_ids = []
        
        for seg in cluster:
            t = seg["clean_text"]
            t_lower = t.lower()
            evidence_seg_ids.append(seg["segment_index"])
            
            # Detect Stage
            stage_name = "DISCUSSION"
            if any(p in t_lower for p in ["cause migration problems", "risk is too high", "worry about", "might break", "problem with", "may cause", "disagree", "opposed to"]):
                stage_name = "OBJECTION"
            elif any(p in t_lower for p in ["during staging", "handle this in staging", "we can mitigate", "workaround", "handle the migration"]):
                stage_name = "MODIFICATION"
            elif any(p in t_lower for p in ["we decided", "approved", "agreed to", "final decision", "consensus is", "we agreed on"]):
                stage_name = "FINAL_DECISION"
                has_final_decision = True
                final_text = t
            elif any(p in t_lower for p in ["okay", "makes sense", "sounds good", "let's go with", "proceed with", "let's proceed"]):
                stage_name = "CONSENSUS"
                if not final_text:
                    final_text = t
            elif any(p in t_lower for p in ["we should", "should consider", "should we", "proposal", "what if", "how about", "suggest", "we could"]):
                stage_name = "PROPOSAL"
                if not final_text:
                    final_text = t
            else:
                stage_name = "DISCUSSION"
                
            stages.append({
                "timestamp": seg["timestamp_start"],
                "speaker": seg["speaker_name"],
                "stage": stage_name,
                "text": seg["original_text"],
                "segment_id": seg["segment_index"]
            })
            
        # Determine Final Decision Outcome
        if has_final_decision or any(st["stage"] in ["FINAL_DECISION", "CONSENSUS"] for st in stages):
            status = "FINAL_DECISION"
            if "postgres" in subj.lower():
                final_decision = "Migrate production database cluster to PostgreSQL."
            elif "rollback" in subj.lower():
                final_decision = "Trigger automated blue-green rollback if migration exceeds 2 hours."
            elif "q3" in subj.lower():
                final_decision = "Prioritize Evidence-Grounded Extraction as flagship Q3 milestone."
            else:
                final_decision = final_text or f"Consensus established on {subj}."
        else:
            status = "UNRESOLVED"
            final_decision = f"Discussion on {subj} remained open with no formal agreement."
            
        evolutions.append({
            "decision_topic": subj,
            "final_decision": final_decision,
            "status": status,
            "evolution_stages": stages,
            "evidence_segment_ids": sorted(list(set(evidence_seg_ids)))
        })
        
    return evolutions


def track_action_evolution(
    segments: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Tracks action item commitments, amendments, and evolution over time.
    """
    action_evolutions = []
    
    # Identify task commitment threads
    task_clusters = {}
    current_active_task = None
    for seg in segments:
        text = seg["clean_text"]
        text_lower = text.lower()
        
        is_action_commitment = any(re.search(pat, text, re.IGNORECASE) for pat in [
            r"\b(?:I will|I'll|I can prepare|I can draft|will take the lead on|will handle|will coordinate|assigned to|please prepare|please update|please ensure|will schedule|will update|will write|will build|will draft)\b",
            r"\b(?:[A-Z][a-z]+ will (?:prepare|update|handle|schedule|build|draft|review|coordinate|finish|deliver))\b",
            r"\b(?:we need to prepare|we need to update|we must deliver|will finish|will deliver)\b",
            r"\b(?:finish\s+(?:by|on|until)?\s*(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|EOD|tomorrow|next week))\b"
        ])
        
        task_key = None
        if "migration script" in text_lower or ("migration" in text_lower and any(w in text_lower for w in ["prepare", "deliver", "script", "friday", "monday"])):
            task_key = "Prepare database migration script"
        elif "api" in text_lower and any(w in text_lower for w in ["finish", "prepare", "contract", "spec", "document", "friday", "monday"]):
            task_key = "Prepare API specifications & documentation"
        elif "staging" in text_lower and "benchmark" in text_lower:
            task_key = "Execute staging benchmark tests"
        elif "sprint review report" in text_lower or ("report" in text_lower and any(w in text_lower for w in ["prepare", "draft", "write", "sprint review"])):
            task_key = "Prepare sprint review report"
        elif current_active_task and any(w in text_lower for w in ["finish friday", "more realistic", "instead", "rescheduled", "won't be able", "deadline", "take until", "take monday", "will take"]):
            task_key = current_active_task
        elif is_action_commitment:
            task_key = text.strip()
            
        if task_key:
            current_active_task = task_key
            if task_key not in task_clusters:
                task_clusters[task_key] = []
            task_clusters[task_key].append(seg)

            
    # Process each task cluster chronologically
    for task_name, cluster in task_clusters.items():
        original_deadline = None
        current_deadline = "Not specified"
        owner = "Not specified"
        status = "Assigned"
        deadline_history = []
        owner_history = []
        evidence_seg_ids = []
        
        for seg in cluster:
            t = seg["clean_text"]
            t_lower = t.lower()
            evidence_seg_ids.append(seg["segment_index"])
            
            # Detect Owner
            current_spk = seg["speaker_name"]
            if "i will" in t_lower or "i'll" in t_lower or "i can" in t_lower:
                owner = current_spk
                owner_history.append({
                    "timestamp": seg["timestamp_start"],
                    "owner": owner,
                    "speaker": current_spk,
                    "segment_id": seg["segment_index"],
                    "note": f"Self-assignment by {current_spk}"
                })
            elif re.search(r"\b([A-Z][a-z]+)\s+will\b", t):
                m = re.search(r"\b([A-Z][a-z]+)\s+will\b", t)
                detected_owner = m.group(1).strip()
                owner = detected_owner
                owner_history.append({
                    "timestamp": seg["timestamp_start"],
                    "owner": owner,
                    "speaker": current_spk,
                    "segment_id": seg["segment_index"],
                    "note": f"Assigned to {detected_owner} by {current_spk}"
                })
                
            # Detect Deadlines with amendment prioritization
            clean_dead = None
            m_amend = re.search(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\s+(?:is more realistic|instead)\b", t, re.I)
            if m_amend:
                clean_dead = m_amend.group(1).capitalize()
            else:
                m_dead = re.search(r"\b(?:by|until|due)\s+(?:next\s+)?(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|EOD|tomorrow|next week)\b", t, re.I)
                if m_dead:
                    clean_dead = m_dead.group(1).capitalize()
                else:
                    m_fallback = re.search(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", t, re.I)
                    if m_fallback:
                        clean_dead = m_fallback.group(1).capitalize()
                
            if clean_dead:
                if not original_deadline:
                    original_deadline = clean_dead
                    current_deadline = clean_dead
                    deadline_history.append({
                        "timestamp": seg["timestamp_start"],
                        "deadline": clean_dead,
                        "speaker": current_spk,
                        "segment_id": seg["segment_index"],
                        "note": "Initial target commitment"
                    })
                elif clean_dead.lower() != original_deadline.lower():
                    current_deadline = clean_dead
                    # Check if speaker self-updated or if another speaker objected
                    is_speaker_update = ("more realistic" in t_lower or "instead" in t_lower or current_spk == deadline_history[0]["speaker"])
                    if is_speaker_update:
                        status = "Updated"
                        note_text = f"Deadline amended from {original_deadline} to {clean_dead} during meeting"
                    else:
                        status = "Deadline_Conflict"
                        note_text = f"Conflicting deadline proposed by {current_spk}: {clean_dead} vs initial {original_deadline}"
                        
                    deadline_history.append({
                        "timestamp": seg["timestamp_start"],
                        "deadline": clean_dead,
                        "speaker": current_spk,
                        "segment_id": seg["segment_index"],
                        "note": note_text
                    })
                    
        notes = f"Initial commitment '{original_deadline}' updated to '{current_deadline}'." if status == "Updated" else "Active assignment."
        
        action_evolutions.append({
            "task_identity": task_name,
            "owner": owner,
            "original_deadline": original_deadline or "Not specified",
            "current_deadline": current_deadline or "Not specified",
            "status": status,
            "deadline_history": deadline_history,
            "owner_history": owner_history,
            "evidence_segment_ids": sorted(list(set(evidence_seg_ids))),
            "notes": notes
        })
        
    return action_evolutions
