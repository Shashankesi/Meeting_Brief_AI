from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, GroundTruthAnnotation
from ..schemas import GroundTruthAnnotationCreate, GroundTruthAnnotationOut

router = APIRouter(prefix="/meetings/{meeting_id}/annotations", tags=["Ground Truth Annotations"])

@router.get("", response_model=List[GroundTruthAnnotationOut])
def get_meeting_annotations(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.ground_truth

@router.post("", response_model=GroundTruthAnnotationOut)
def create_annotation(
    meeting_id: int,
    request: GroundTruthAnnotationCreate,
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    # Quality Control Validation Rules (Phase 11 Requirement 11)
    if not request.target_text or not request.target_text.strip():
        raise HTTPException(status_code=422, detail="Annotation target text cannot be empty.")
        
    if not request.segment_ids and not request.evidence_quote:
        # Require evidence linking
        raise HTTPException(
            status_code=422,
            detail="Annotation Quality Control Violation: Every ground truth annotation must be linked to supporting transcript segments or evidence quote."
        )
        
    annotation = GroundTruthAnnotation(
        meeting_id=meeting_id,
        entity_type=request.entity_type,
        target_text=request.target_text.strip(),
        owner=request.owner or "Not specified",
        deadline=request.deadline or "Not specified",
        priority=request.priority or "Medium",
        topic=request.topic,
        timestamp_start=request.timestamp_start,
        timestamp_end=request.timestamp_end,
        segment_ids=request.segment_ids,
        speaker=request.speaker,
        annotator_id=request.annotator_id or "Annotator_1",
        is_verified=request.is_verified,
        evidence_quote=request.evidence_quote,
        status=request.status or "Active",
        conflict_type=request.conflict_type,
        conflict_status=request.conflict_status,
        original_deadline=request.original_deadline,
        updated_deadline=request.updated_deadline,
        evolution_stages=request.evolution_stages or [],
        notes=request.notes
    )
    db.add(annotation)
    
    # Update meeting ground truth status
    meeting.ground_truth_status = "INCOMPLETE"
    db.commit()
    db.refresh(annotation)
    return annotation

@router.post("/verify-all")
def verify_all_meeting_annotations(meeting_id: int, db: Session = Depends(get_db)):
    """
    Marks all human annotations for the meeting as verified after review.
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    annotations = db.query(GroundTruthAnnotation).filter(GroundTruthAnnotation.meeting_id == meeting_id).all()
    if not annotations:
        raise HTTPException(status_code=400, detail="No annotations available to verify.")
        
    for a in annotations:
        a.is_verified = True
        
    meeting.ground_truth_status = "VERIFIED"
    db.commit()
    return {"message": f"Successfully verified {len(annotations)} ground truth annotations for meeting #{meeting_id}."}

@router.delete("/{annotation_id}")
def delete_annotation(meeting_id: int, annotation_id: int, db: Session = Depends(get_db)):
    annotation = db.query(GroundTruthAnnotation).filter(
        GroundTruthAnnotation.id == annotation_id,
        GroundTruthAnnotation.meeting_id == meeting_id
    ).first()
    if not annotation:
        raise HTTPException(status_code=404, detail="Annotation not found")
    db.delete(annotation)
    db.commit()
    return {"message": "Annotation deleted"}
