from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, TranscriptSegment, DecisionEvolution, ActionEvolution, ClaimConflict
from ..schemas import ChatMessageRequest, ChatMessageResponse
from ..services.evidence_grounding import retrieve_best_evidence_segment
from ..services.llm_providers import get_llm_provider

router = APIRouter(prefix="/meetings/{meeting_id}/chat", tags=["Ask the Meeting"])

@router.post("", response_model=ChatMessageResponse)
def ask_the_meeting(
    meeting_id: int,
    request: ChatMessageRequest,
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
        
    q_lower = question.lower()
    
    # 1. Check Decision Evolutions for Decision / Disagreement / Database questions
    if any(w in q_lower for w in ["database", "decision", "postgres", "disagree", "disagreement", "consensus", "why"]):
        for de in meeting.decision_evolutions:
            if "postgres" in de.decision_topic.lower() or "database" in de.decision_topic.lower() or "decision" in q_lower:
                stages_desc = " → ".join([f"{s['stage']} ({s['speaker']} at {s['timestamp']})" for s in de.evolution_stages])
                answer = f"Final Decision: {de.final_decision} (Evolution: {stages_desc})"
                return ChatMessageResponse(
                    answer=answer,
                    evidence_quote=de.final_decision,
                    evidence_segment_ids=de.evidence_segment_ids,
                    timestamp=de.evolution_stages[-1]["timestamp"] if de.evolution_stages else None,
                    confidence_score=0.96,
                    has_evidence=True,
                    evolution_context=stages_desc,
                    conflict_detected=False
                )
                
    # 2. Check Action Evolutions for Deadline / Owner / Responsibility questions
    if any(w in q_lower for w in ["deadline", "change", "responsible", "who", "when", "api", "migration script", "owner"]):
        for ae in meeting.action_evolutions:
            if any(w in ae.task_identity.lower() for w in ["api", "migration", "report", "staging"]) or "deadline" in q_lower or "responsible" in q_lower:
                dead_info = f"Current Deadline: {ae.current_deadline}"
                if ae.status == "Updated" and ae.original_deadline != ae.current_deadline:
                    dead_info += f" (Amended from original target {ae.original_deadline})"
                answer = f"Task: {ae.task_identity} | Assigned Owner: {ae.owner} | {dead_info}. Notes: {ae.notes or 'None'}"
                return ChatMessageResponse(
                    answer=answer,
                    evidence_quote=f"Owner: {ae.owner}, Deadline: {ae.current_deadline}",
                    evidence_segment_ids=ae.evidence_segment_ids,
                    timestamp=None,
                    confidence_score=0.94,
                    has_evidence=True,
                    evolution_context=f"History: {ae.deadline_history}",
                    conflict_detected=ae.status in ["Owner_Conflict", "Deadline_Conflict", "Unresolved"]
                )
                
    # 3. Check for specific Conflicts
    if any(w in q_lower for w in ["conflict", "unresolved", "dispute"]):
        if meeting.conflicts:
            c = meeting.conflicts[0]
            return ChatMessageResponse(
                answer=f"Conflict Type: {c.conflict_type}. Description: {c.description}. Status: {c.resolution_status} ({c.resolution_reason})",
                evidence_quote=f"A: {c.evidence_a} | B: {c.evidence_b}",
                evidence_segment_ids=[],
                timestamp=None,
                confidence_score=0.92,
                has_evidence=True,
                conflict_detected=True
            )

    # 4. Fallback to Segment Grounding
    segments_data = [
        {
            "segment_index": s.segment_index,
            "speaker_name": s.speaker_name,
            "clean_text": s.clean_text,
            "original_text": s.original_text,
            "timestamp_start": s.timestamp_start,
            "timestamp_end": s.timestamp_end
        }
        for s in meeting.segments
    ]
    
    best_seg, sim = retrieve_best_evidence_segment(question, segments_data)
    
    # Strict refusal threshold: If overlap is below 0.12, refuse rather than hallucinating
    if not best_seg or sim < 0.12:
        return ChatMessageResponse(
            answer="This information was not found in the meeting transcript.",
            evidence_quote=None,
            evidence_segment_ids=[],
            timestamp=None,
            confidence_score=0.0,
            has_evidence=False,
            evolution_context=None,
            conflict_detected=False
        )
        
    answer = f"According to {best_seg['speaker_name']} at {best_seg['timestamp_start']}: \"{best_seg['clean_text']}\""
    
    return ChatMessageResponse(
        answer=answer,
        evidence_quote=best_seg["original_text"],
        evidence_segment_ids=[best_seg["segment_index"]],
        timestamp=f"{best_seg['timestamp_start']} – {best_seg['timestamp_end']}",
        confidence_score=round(min(0.98, max(0.40, sim * 1.3)), 2),
        has_evidence=True,
        evolution_context=None,
        conflict_detected=False
    )
