import numpy as np
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, HumanEvaluation
from ..schemas import HumanEvaluationCreate, HumanEvaluationOut

router = APIRouter(prefix="/meetings/{meeting_id}/evaluations", tags=["Evaluation"])

@router.get("", response_model=List[HumanEvaluationOut])
def get_human_evaluations(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.evaluations

@router.post("", response_model=HumanEvaluationOut)
def submit_human_evaluation(
    meeting_id: int,
    request: HumanEvaluationCreate,
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    evaluation = HumanEvaluation(
        meeting_id=meeting_id,
        evaluator_name=request.evaluator_name.strip() or "Anonymous Evaluator",
        method_rated=request.method_rated,
        factual_correctness=request.factual_correctness,
        completeness=request.completeness,
        conciseness=request.conciseness,
        action_item_usefulness=request.action_item_usefulness,
        decision_accuracy=request.decision_accuracy,
        evidence_quality=request.evidence_quality,
        overall_usefulness=request.overall_usefulness,
        qualitative_feedback=request.qualitative_feedback
    )
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    return evaluation

@router.get("/summary")
def get_evaluation_summary_stats(meeting_id: int, db: Session = Depends(get_db)):
    evals = db.query(HumanEvaluation).filter(HumanEvaluation.meeting_id == meeting_id).all()
    if not evals:
        return {
            "total_evaluators": 0,
            "has_data": False,
            "metrics": {}
        }
        
    criteria_keys = [
        "factual_correctness", "completeness", "conciseness",
        "action_item_usefulness", "decision_accuracy", "evidence_quality", "overall_usefulness"
    ]
    
    metrics = {}
    for k in criteria_keys:
        vals = [getattr(e, k) for e in evals]
        metrics[k] = {
            "mean": round(float(np.mean(vals)), 2),
            "median": round(float(np.median(vals)), 2),
            "stddev": round(float(np.std(vals)), 2)
        }
        
    return {
        "total_evaluators": len(evals),
        "has_data": True,
        "metrics": metrics
    }
