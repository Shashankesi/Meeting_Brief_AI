import os
import re
import hashlib
import shutil
import time
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Meeting, Participant, TranscriptSegment, Topic, Decision, ActionItem, Question, Risk, UnresolvedIssue, FollowUpItem, ClaimVerification
from ..schemas import MeetingOut, SpeakerRenameRequest, TranscriptSegmentOut, ParticipantOut
from ..services.transcription import extract_text_from_file, parse_transcript_text_to_segments
from ..services.preprocessing import preprocess_segments, sanitize_meeting_title
from ..services.extractor import extract_structured_information
from ..services.evidence_grounding import ground_claims_with_evidence
from ..services.confidence_scorer import compute_evidence_confidence_score
from ..services.hallucination_checker import verify_extracted_claims
from ..services.brief_generator import generate_evidence_grounded_brief
from ..services.baseline_runner import run_baseline_summary
from ..services.llm_providers import get_llm_provider
from ..config import settings

router = APIRouter(prefix="/meetings", tags=["Meetings"])

@router.get("", response_model=List[MeetingOut])
def list_meetings(
    mode: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List meetings with strict data isolation:
    - mode="user": Real user-uploaded meetings (is_demo=False, dataset_tag="User Upload" or dataset_split is null)
    - mode="research": Verified research benchmark meetings (dataset_tag="Research Benchmark" or dataset_split is not null)
    - mode="demo": Demonstration dataset meetings (is_demo=True or dataset_tag="Demo Dataset")
    - mode=None: All meetings
    """
    query = db.query(Meeting)
    if mode == "user":
        query = query.filter(
            Meeting.is_demo == False,
            Meeting.dataset_tag == "User Upload"
        )
    elif mode == "research":
        query = query.filter(
            Meeting.is_demo == False,
            (Meeting.dataset_split.isnot(None)) | (Meeting.dataset_tag == "Research Benchmark")
        )
    elif mode == "demo":
        query = query.filter(
            (Meeting.is_demo == True) | (Meeting.dataset_tag == "Demo Dataset")
        )
        
    return query.order_by(Meeting.created_at.desc(), Meeting.id.desc()).all()

@router.get("/{meeting_id}", response_model=MeetingOut)
def get_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting

@router.get("/{meeting_id}/segments", response_model=List[TranscriptSegmentOut])
def get_meeting_segments(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting.segments

@router.post("/upload", response_model=MeetingOut)
async def upload_meeting(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    llm_provider_name: str = Form("offline_heuristic"),
    model_name: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
    force_upload: str = Form("false"),
    db: Session = Depends(get_db)
):
    import hashlib
    start_time = time.time()
    
    # Save uploaded file and compute SHA-256 hash
    raw_filename = os.path.basename(file.filename or "uploaded_meeting.txt")
    clean_name = re.sub(r'[^a-zA-Z0-9_.-]', '_', raw_filename)
    file_ext = os.path.splitext(clean_name)[1].lower().replace(".", "")
    saved_path = os.path.join(settings.UPLOAD_DIR, f"{int(time.time())}_{clean_name}")
    
    hasher = hashlib.sha256()
    with open(saved_path, "wb") as buffer:
        while chunk := file.file.read(8192):
            hasher.update(chunk)
            buffer.write(chunk)
            
    file_hash = hasher.hexdigest()
    
    # Duplicate Detection
    is_forced = force_upload is True or str(force_upload).lower() in ("true", "1", "yes")
    if not is_forced:
        existing_dup = db.query(Meeting).filter(
            Meeting.file_hash == file_hash,
            Meeting.status == "completed"
        ).first()
        if existing_dup:
            if os.path.exists(saved_path):
                try:
                    os.remove(saved_path)
                except Exception:
                    pass
            raise HTTPException(
                status_code=409,
                detail=f"Duplicate meeting detected: This file has already been uploaded as '{existing_dup.title}' (Meeting #{existing_dup.id}). Set force_upload=true to upload anyway."
            )
            
    telemetry = {
        "transcription_time_sec": 0.0,
        "extraction_time_sec": 0.0,
        "evidence_grounding_time_sec": 0.0,
        "temporal_reasoning_time_sec": 0.0,
        "brief_generation_time_sec": 0.0,
        "total_pipeline_time_sec": 0.0
    }
    
    # Extract text from file or transcribe audio
    t_transcribe_start = time.time()
    try:
        raw_text = extract_text_from_file(saved_path, file_ext)
        telemetry["transcription_time_sec"] = round(time.time() - t_transcribe_start, 3)
    except Exception as e:
        # Clean up file on failure
        if os.path.exists(saved_path):
            try:
                os.remove(saved_path)
            except Exception:
                pass
        error_detail = str(e) if str(e) else "Could not extract intelligible meeting text from the provided file."
        raise HTTPException(status_code=400, detail=error_detail)
        
    if not raw_text or len(raw_text.strip()) < 5:
        if os.path.exists(saved_path):
            try:
                os.remove(saved_path)
            except Exception:
                pass
        raise HTTPException(status_code=400, detail="Could not extract intelligible meeting text: file contains no readable speech or text content.")
        
    # Parse transcript and speaker attribution
    raw_segs, participants, duration = parse_transcript_text_to_segments(raw_text)
    clean_segs = preprocess_segments(raw_segs)
    
    meeting_title = sanitize_meeting_title(title, raw_filename)
    
    # Create Meeting Record
    meeting = Meeting(
        title=meeting_title,
        date=time.strftime("%Y-%m-%d"),
        duration_seconds=duration,
        original_filename=clean_name,
        file_type=file_ext,
        file_path=saved_path,
        file_hash=file_hash,
        status="processing",
        num_speakers=len(participants),
        is_demo=False,
        dataset_tag="User Upload",
        dataset_split=None,
        ground_truth_status="NOT_ANNOTATED"
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    try:
        # Store participants & segments
        for p in participants:
            db.add(Participant(
                meeting_id=meeting.id,
                speaker_id=p["speaker_id"],
                speaker_name=p["speaker_name"],
                utterance_count=p["utterance_count"],
                speaking_time_seconds=p["speaking_time_seconds"]
            ))
            
        for s in clean_segs:
            db.add(TranscriptSegment(
                meeting_id=meeting.id,
                segment_index=s["segment_index"],
                speaker_id=s["speaker_id"],
                speaker_name=s["speaker_name"],
                timestamp_start=s["timestamp_start"],
                timestamp_end=s["timestamp_end"],
                seconds_start=s["seconds_start"],
                seconds_end=s["seconds_end"],
                original_text=s["original_text"],
                clean_text=s["clean_text"]
            ))
        db.commit()
        
        # Import Phase 10 & Phase 21 engine components
        from ..services.temporal_engine import build_claims_and_evidence_graph
        from ..services.evolution_engine import track_decision_evolution, track_action_evolution
        from ..services.conflict_engine import detect_and_resolve_conflicts
        from ..services.claim_verifier import verify_all_claims
        from ..services.commitment_validator import validate_all_extractions
        from ..services.executive_summarizer import generate_structured_executive_summary
        from ..models import MeetingClaim, EvidenceReference, ClaimRelationship, ClaimConflict, DecisionEvolution, ActionEvolution

        # Run structured extraction
        t_ext_start = time.time()
        provider = get_llm_provider(llm_provider_name, model_name, api_key)
        extractions = extract_structured_information(clean_segs, provider)
        telemetry["extraction_time_sec"] = round(time.time() - t_ext_start, 3)
        
        # --- PHASE 21: SEMANTIC COMMITMENT VALIDATION ---
        t_val_start = time.time()
        val_results = validate_all_extractions(extractions, clean_segs)
        telemetry["validation_time_sec"] = round(time.time() - t_val_start, 3)
        telemetry["validation_telemetry"] = val_results["telemetry"]
        
        t_ev_start = time.time()
        all_candidate_decisions = val_results["verified_decisions"] + val_results["needs_review_decisions"] + val_results["rejected_decisions"]
        all_candidate_actions = val_results["verified_actions"] + val_results["needs_review_actions"] + val_results["rejected_actions"]
        
        grounded_decisions = ground_claims_with_evidence(all_candidate_decisions, clean_segs, "decision")
        grounded_actions = ground_claims_with_evidence(all_candidate_actions, clean_segs, "action_item")
        telemetry["evidence_grounding_time_sec"] = round(time.time() - t_ev_start, 3)
        
        for t in extractions["topics"]:
            db.add(Topic(meeting_id=meeting.id, **t))
            
        for d in grounded_decisions:
            conf_score, conf_reason = compute_evidence_confidence_score(d, bool(d.get("evidence_quote")), 0.85)
            d["confidence_score"] = conf_score
            d["confidence_reason"] = conf_reason
            # Exclude transient non-model keys if present
            d_clean = {k: v for k, v in d.items() if k in ["decision", "speaker_id", "speaker_name", "timestamp_start", "timestamp_end", "evidence_quote", "evidence_segment_ids", "confidence_score", "confidence_reason", "validation_status", "validation_score", "validation_reason", "context_segment_ids"]}
            db.add(Decision(meeting_id=meeting.id, **d_clean))
            
        for a in grounded_actions:
            conf_score, conf_reason = compute_evidence_confidence_score(a, bool(a.get("evidence_quote")), 0.85)
            a["confidence_score"] = conf_score
            a["confidence_reason"] = conf_reason
            a_clean = {k: v for k, v in a.items() if k in ["task", "owner", "deadline", "priority", "status", "timestamp_start", "timestamp_end", "evidence_quote", "evidence_segment_ids", "confidence_score", "confidence_reason", "validation_status", "validation_score", "validation_reason", "context_segment_ids"]}
            db.add(ActionItem(meeting_id=meeting.id, **a_clean))
            
        for q in extractions["questions"]:
            db.add(Question(meeting_id=meeting.id, **q))
        for r in extractions["risks"]:
            db.add(Risk(meeting_id=meeting.id, **r))
        for u in extractions["unresolved_issues"]:
            db.add(UnresolvedIssue(meeting_id=meeting.id, **u))
        for f in extractions["follow_up_items"]:
            db.add(FollowUpItem(meeting_id=meeting.id, **f))
            
        # Filter for verified items in downstream graph & summary
        verified_grounded_decisions = [d for d in grounded_decisions if d.get("validation_status") in ["VERIFIED_DECISION", "LIKELY_DECISION"]]
        verified_grounded_actions = [a for a in grounded_actions if a.get("validation_status") in ["VERIFIED_ACTION", "LIKELY_ACTION"]]

        # --- PHASE 10: TEMPORAL EVOLUTION, GRAPH & CONFLICTS ---
        t_temp_start = time.time()
        dec_evolutions = track_decision_evolution(clean_segs)
        for de in dec_evolutions:
            db.add(DecisionEvolution(meeting_id=meeting.id, **de))
            
        act_evolutions = track_action_evolution(clean_segs)
        for ae in act_evolutions:
            db.add(ActionEvolution(meeting_id=meeting.id, **ae))
            
        verified_extractions = {
            "decisions": verified_grounded_decisions,
            "action_items": verified_grounded_actions,
            "topics": extractions["topics"],
            "questions": extractions["questions"],
            "risks": extractions["risks"],
            "unresolved_issues": extractions["unresolved_issues"],
            "follow_up_items": extractions["follow_up_items"]
        }
        claims_data, ev_refs_data, rels_data = build_claims_and_evidence_graph(clean_segs, verified_extractions)
        conflicts_data = detect_and_resolve_conflicts(clean_segs, claims_data, act_evolutions, dec_evolutions)
        for conf_item in conflicts_data:
            db.add(ClaimConflict(meeting_id=meeting.id, **conf_item))
            
        verified_claims_data, verif_summary = verify_all_claims(claims_data, clean_segs, conflicts_data)
        telemetry["temporal_reasoning_time_sec"] = round(time.time() - t_temp_start, 3)
        
        # Store Claims and Evidence References
        claim_id_to_db_id = {}
        for c in verified_claims_data:
            db_c = MeetingClaim(
                claim_id=c["claim_id"],
                meeting_id=meeting.id,
                claim_type=c["claim_type"],
                claim_text=c["claim_text"],
                speaker_name=c.get("speaker_name"),
                timestamp_start=c.get("timestamp_start"),
                timestamp_end=c.get("timestamp_end"),
                confidence_score=c.get("confidence_score", 0.85),
                confidence_reason=c.get("confidence_reason"),
                verification_status=c.get("verification_status", "SUPPORTED")
            )
            db.add(db_c)
            db.flush()
            claim_id_to_db_id[c["claim_id"]] = db_c.id
            
        for ref in ev_refs_data:
            claim_db_id = claim_id_to_db_id.get(ref["claim_id"])
            if claim_db_id:
                db.add(EvidenceReference(
                    meeting_id=meeting.id,
                    claim_id=claim_db_id,
                    segment_id=ref["segment_id"],
                    relationship_type=ref.get("relationship_type", "SUPPORTS"),
                    similarity_score=ref.get("similarity_score", 0.0),
                    speaker_consistency=ref.get("speaker_consistency", 1.0),
                    temporal_consistency=ref.get("temporal_consistency", 1.0),
                    entity_consistency=ref.get("entity_consistency", 1.0),
                    commitment_strength=ref.get("commitment_strength", 1.0),
                    evidence_score=ref.get("evidence_score", 90.0),
                    quote_text=ref.get("quote_text")
                ))
                
        for rel in rels_data:
            db.add(ClaimRelationship(
                meeting_id=meeting.id,
                source_claim_id=rel["source_claim_id"],
                target_claim_id=rel["target_claim_id"],
                relationship_type=rel["relationship_type"],
                temporal_order=rel["temporal_order"],
                confidence_score=rel["confidence_score"],
                notes=rel.get("notes")
            ))
            
        # Generate Structured Brief and Baseline
        t_brief_start = time.time()
        structured_summary, clean_md, suggested_agenda = generate_structured_executive_summary(
            meeting_meta={"title": meeting.title, "duration_seconds": duration},
            topics=extractions["topics"],
            verified_decisions=verified_grounded_decisions,
            verified_actions=verified_grounded_actions,
            questions=extractions["questions"],
            risks=extractions["risks"],
            unresolved=extractions["unresolved_issues"],
            follow_ups=extractions["follow_up_items"],
            decision_evolutions=dec_evolutions,
            action_evolutions=act_evolutions,
            conflicts=conflicts_data,
            participants=participants,
            all_segments=clean_segs,
            llm_provider=provider
        )
        baseline_res = run_baseline_summary(raw_text, provider)
        telemetry["brief_generation_time_sec"] = round(time.time() - t_brief_start, 3)
        
        # Claim-Level Hallucination Verification
        claims_to_check = [
            {"text": d["decision"], "category": "decision", "speaker": d.get("speaker_name")} for d in verified_grounded_decisions
        ] + [
            {"text": f"{a['task']} (Owner: {a['owner']}, Deadline: {a['deadline']})", "category": "action_item", "speaker": a.get("owner")} for a in verified_grounded_actions
        ]
        
        verifications, verif_metrics = verify_extracted_claims(claims_to_check, clean_segs)
        for v in verifications:
            db.add(ClaimVerification(meeting_id=meeting.id, **v))
            
        elapsed = time.time() - start_time
        telemetry["total_pipeline_time_sec"] = round(elapsed, 3)
        
        # Calculate real average confidence score
        all_scores = [d["confidence_score"] for d in verified_grounded_decisions] + [a["confidence_score"] for a in verified_grounded_actions]
        real_avg_confidence = round(sum(all_scores) / len(all_scores), 2) if all_scores else 0.0
        
        # Update meeting completion status
        meeting.status = "completed"
        meeting.processing_time_seconds = round(elapsed, 2)
        meeting.processing_telemetry = telemetry
        meeting.validation_telemetry = val_results["telemetry"]
        meeting.structured_summary = structured_summary
        meeting.executive_summary = clean_md
        meeting.summary_grounding_status = structured_summary.get("summary_grounding_status", "GROUNDED")
        meeting.suggested_agenda = suggested_agenda
        meeting.baseline_summary = baseline_res.get("summary")
        meeting.evidence_coverage_rate = verif_metrics["evidence_coverage_percent"]
        meeting.unsupported_claim_rate = verif_metrics["hallucination_rate_percent"]
        meeting.total_claims_count = verif_metrics["total_claims"]
        meeting.hallucination_count = verif_metrics["unsupported_count"]
        meeting.avg_confidence_score = real_avg_confidence
        
        db.commit()
        db.refresh(meeting)
        return meeting
    except Exception as e:
        meeting.status = "failed"
        meeting.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=400, detail=f"Meeting processing failed: {e}")

@router.post("/{meeting_id}/rename-speaker", response_model=MeetingOut)
def rename_speaker(
    meeting_id: int,
    request: SpeakerRenameRequest,
    db: Session = Depends(get_db)
):
    """
    Renames a speaker across participants, transcript segments, decisions, and action items.
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    # Update participant
    participant = db.query(Participant).filter(
        Participant.meeting_id == meeting_id,
        Participant.speaker_id == request.speaker_id
    ).first()
    if participant:
        participant.speaker_name = request.new_name
        
    # Update transcript segments
    segments = db.query(TranscriptSegment).filter(
        TranscriptSegment.meeting_id == meeting_id,
        TranscriptSegment.speaker_id == request.speaker_id
    ).all()
    for s in segments:
        s.speaker_name = request.new_name
        
    # Update decisions & action items
    for d in meeting.decisions:
        if d.speaker_id == request.speaker_id or d.speaker_name == request.speaker_id:
            d.speaker_name = request.new_name
            
    for a in meeting.action_items:
        if a.owner == request.speaker_id:
            a.owner = request.new_name
            
    db.commit()
    db.refresh(meeting)
    return meeting

@router.delete("/{meeting_id}")
def delete_meeting(meeting_id: int, db: Session = Depends(get_db)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
        
    # Delete uploaded file if present
    if meeting.file_path and os.path.exists(meeting.file_path):
        try:
            os.remove(meeting.file_path)
        except Exception:
            pass
            
    db.delete(meeting)
    db.commit()
    return {"message": f"Meeting {meeting_id} deleted successfully."}
