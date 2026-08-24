from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, ExperimentRun, HumanEvaluation, ErrorAnalysisRecord
from ..services.report_exporter import generate_markdown_report, generate_latex_report, generate_csv_telemetry

router = APIRouter(prefix="/meetings/{meeting_id}/reports", tags=["Reports & Export"])

@router.get("/markdown")
def export_markdown_report(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    m_dict = {
        "id": meeting.id,
        "title": meeting.title,
        "duration_seconds": meeting.duration_seconds,
        "num_speakers": meeting.num_speakers
    }
    exps = [
        {
            "id": e.id,
            "meeting_id": e.meeting_id,
            "configuration_type": e.configuration_type,
            "model_name": e.model_name,
            "action_item_f1": e.action_item_f1,
            "decision_f1": e.decision_f1,
            "evidence_coverage_rate": e.evidence_coverage_rate,
            "unsupported_claim_rate": e.unsupported_claim_rate,
            "latency_seconds": e.latency_seconds
        }
        for e in meeting.experiments
    ]
    evals = [
        {
            "evaluator_name": h.evaluator_name,
            "factual_correctness": h.factual_correctness,
            "completeness": h.completeness,
            "conciseness": h.conciseness,
            "action_item_usefulness": h.action_item_usefulness,
            "decision_accuracy": h.decision_accuracy,
            "evidence_quality": h.evidence_quality,
            "overall_usefulness": h.overall_usefulness
        }
        for h in meeting.evaluations
    ]
    errors = []
    
    md_content = generate_markdown_report(m_dict, exps, evals, errors)
    return Response(
        content=md_content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=research_report_meeting_{meeting_id}.md"}
    )

@router.get("/latex")
def export_latex_report(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    m_dict = {"id": meeting.id, "title": meeting.title}
    exps = [{"configuration_type": e.configuration_type} for e in meeting.experiments]
    evals = [{"overall_usefulness": h.overall_usefulness} for h in meeting.evaluations]
    
    latex_content = generate_latex_report(m_dict, exps, evals)
    return Response(
        content=latex_content,
        media_type="application/x-latex",
        headers={"Content-Disposition": f"attachment; filename=paper_report_meeting_{meeting_id}.tex"}
    )

@router.get("/csv")
def export_csv_telemetry(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    exps = [
        {
            "id": e.id,
            "meeting_id": e.meeting_id,
            "configuration_type": e.configuration_type,
            "llm_provider": e.llm_provider,
            "model_name": e.model_name,
            "prompt_version": e.prompt_version,
            "action_item_f1": e.action_item_f1,
            "decision_f1": e.decision_f1,
            "evidence_coverage_rate": e.evidence_coverage_rate,
            "unsupported_claim_rate": e.unsupported_claim_rate,
            "latency_seconds": e.latency_seconds,
            "input_tokens": e.input_tokens,
            "output_tokens": e.output_tokens,
            "created_at": str(e.created_at)
        }
        for e in meeting.experiments
    ]
    csv_content = generate_csv_telemetry(exps)
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=experiments_telemetry_meeting_{meeting_id}.csv"}
    )
