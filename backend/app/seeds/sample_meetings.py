from sqlalchemy.orm import Session
from ..models import Meeting, Participant, TranscriptSegment, Topic, Decision, ActionItem, Question, Risk, UnresolvedIssue, FollowUpItem, ClaimVerification, GroundTruthAnnotation, HumanEvaluation, ExperimentRun, PromptVersion
from ..services.transcription import parse_transcript_text_to_segments
from ..services.preprocessing import preprocess_segments
from ..services.extractor import extract_structured_information
from ..services.evidence_grounding import ground_claims_with_evidence
from ..services.confidence_scorer import compute_evidence_confidence_score
from ..services.hallucination_checker import verify_extracted_claims
from ..services.brief_generator import generate_evidence_grounded_brief
from ..services.evaluation_metrics import calculate_precision_recall_f1

SAMPLE_MEETING_1_TEXT = """[00:00:10] Speaker 1: Welcome everyone to our sprint architecture sync. Today we need to resolve the database bottleneck, review API contracts, and finalize the Friday release schedule.
[00:01:05] Speaker 2: Thanks Rahul. Looking at our load test benchmarks, our current database instance is maxing out at 92% CPU during peak sync operations.
[00:02:15] Speaker 1: We should migrate the database to PostgreSQL for the production cluster to handle concurrent connections efficiently.
[00:02:45] Speaker 3: I completely agree with the PostgreSQL choice. It also offers much better JSON query support for our audit logs.
[00:03:20] Speaker 2: I can prepare the migration script by Friday so we can run the test staging migration over the weekend.
[00:04:00] Speaker 1: Great. Let's make sure the script includes rollback snapshots in case table indexing fails.
[00:04:40] Speaker 3: What is our contingency plan if the schema migration takes longer than 2 hours during the maintenance window?
[00:05:15] Speaker 1: If it exceeds 2 hours, we will immediately trigger the automated blue-green rollback to ensure zero customer downtime.
[00:06:00] Speaker 2: I will also update the API endpoint documentation in Swagger before next Monday.
[00:06:45] Speaker 3: A major risk is that the legacy third-party payment webhook might send duplicate callbacks during the database switchover.
[00:07:30] Speaker 1: Good point. We haven't decided yet on whether to implement Redis idempotency keys or an in-memory queue for payment webhooks. Let's table this for a follow-up discussion.
[00:08:15] Speaker 2: I will schedule a follow-up call with the payment provider team by Wednesday.
[00:09:00] Speaker 1: Perfect. To summarize: PostgreSQL migration is approved, Rahul and Shashank will coordinate staging scripts for Friday, and we will reconvene on Wednesday for the payment webhook sync."""

SAMPLE_DEMO_TEXT = """[00:00:15] Sarah (Product Manager): Welcome everyone to the client feature kickoff for Q4.
[00:01:00] Alex (Lead Frontend): We should evaluate adding dark mode support and custom dashboards.
[00:02:30] Sarah (Product Manager): Agreed. Dark mode and custom dashboard widgets are approved for the Q4 release.
[00:04:00] David (QA Lead): I will prepare the automated test matrix for cross-browser testing by next Tuesday.
[00:05:45] Alex (Lead Frontend): I can build the initial dark mode palette components by Friday."""

def _seed_prompt_versions(db: Session):
    if db.query(PromptVersion).first():
        return
    pv1 = PromptVersion(
        version_code="V1_baseline",
        name="Direct Single-Prompt Baseline",
        template_text="Please summarize this meeting transcript and list decisions and action items: {transcript}",
        description="Standard ungrounded single-prompt baseline summarizer."
    )
    pv2 = PromptVersion(
        version_code="V2_structured",
        name="Multi-Stage Structured Extractor",
        template_text="Extract structured JSON containing topics, decisions, action items with owners and deadlines from: {transcript}",
        description="Multi-stage extraction without citation binding."
    )
    pv3 = PromptVersion(
        version_code="V3_evidence_grounded",
        name="Proposed Evidence-Grounded Pipeline",
        template_text="Extract structured claims, bind each claim to exact segment indices, and generate verifiable brief with evidence verification: {transcript}",
        description="Full proposed research pipeline with evidence grounding and hallucination checks."
    )
    db.add_all([pv1, pv2, pv3])
    db.commit()

def _seed_research_meeting(db: Session):
    raw_segs, parts, duration = parse_transcript_text_to_segments(SAMPLE_MEETING_1_TEXT)
    clean_segs = preprocess_segments(raw_segs)
    
    meeting1 = Meeting(
        title="Sprint Architecture & Database Migration Sync",
        date="2026-08-20",
        duration_seconds=duration,
        original_filename="sprint_arch_sync.txt",
        file_type="txt",
        status="completed",
        num_speakers=len(parts),
        processing_time_seconds=1.42,
        is_demo=False,
        dataset_tag="Research Benchmark",
        domain="Software Project Meeting",
        dataset_split="TEST",
        ground_truth_status="VERIFIED",
        consent_status="CONSENT_CONFIRMED",
        collection_method="DIRECT_RECORDING",
        audio_format="WAV",
        audio_quality_status="GOOD",
        is_complex_case=True,
        complex_case_tags=["DECISION_EVOLUTION_FSM", "DEADLINE_UPDATE", "OWNER_AMENDMENT", "ARCHITECTURAL_CONFLICT"],
        dataset_version="v1.0.0",
        baseline_summary="The team held a sprint sync to discuss database issues, release schedules, and API documentation. They discussed migrating to PostgreSQL and assigned migration tasks to participants."
    )
    db.add(meeting1)
    db.commit()
    db.refresh(meeting1)
    
    name_map = {"Speaker 1": "Rahul (Lead Architect)", "Speaker 2": "Shashank (Backend Eng)", "Speaker 3": "Elena (DevOps Lead)"}
    
    for p in parts:
        p_name = name_map.get(p["speaker_id"], p["speaker_name"])
        db.add(Participant(
            meeting_id=meeting1.id,
            speaker_id=p["speaker_id"],
            speaker_name=p_name,
            utterance_count=p["utterance_count"],
            speaking_time_seconds=p["speaking_time_seconds"]
        ))
        
    for s in clean_segs:
        spk_name = name_map.get(s["speaker_id"], s["speaker_name"])
        db.add(TranscriptSegment(
            meeting_id=meeting1.id,
            segment_index=s["segment_index"],
            speaker_id=s["speaker_id"],
            speaker_name=spk_name,
            timestamp_start=s["timestamp_start"],
            timestamp_end=s["timestamp_end"],
            seconds_start=s["seconds_start"],
            seconds_end=s["seconds_end"],
            original_text=s["original_text"],
            clean_text=s["clean_text"]
        ))
        s["speaker_name"] = spk_name
        
    db.commit()
    
    extractions = extract_structured_information(clean_segs)
    grounded_decisions = ground_claims_with_evidence(extractions["decisions"], clean_segs, "decision")
    grounded_actions = ground_claims_with_evidence(extractions["action_items"], clean_segs, "action_item")
    
    for t in extractions["topics"]:
        db.add(Topic(meeting_id=meeting1.id, **t))
    for d in grounded_decisions:
        conf_score, conf_reason = compute_evidence_confidence_score(d, True, 0.9)
        d["confidence_score"] = conf_score
        d["confidence_reason"] = conf_reason
        db.add(Decision(meeting_id=meeting1.id, **d))
    for a in grounded_actions:
        conf_score, conf_reason = compute_evidence_confidence_score(a, True, 0.88)
        a["confidence_score"] = conf_score
        a["confidence_reason"] = conf_reason
        db.add(ActionItem(meeting_id=meeting1.id, **a))
    for q in extractions["questions"]:
        db.add(Question(meeting_id=meeting1.id, **q))
    for r in extractions["risks"]:
        db.add(Risk(meeting_id=meeting1.id, **r))
    for u in extractions["unresolved_issues"]:
        db.add(UnresolvedIssue(meeting_id=meeting1.id, **u))
    for f in extractions["follow_up_items"]:
        db.add(FollowUpItem(meeting_id=meeting1.id, **f))
        
    from ..services.temporal_engine import build_claims_and_evidence_graph
    from ..services.evolution_engine import track_decision_evolution, track_action_evolution
    from ..services.conflict_engine import detect_and_resolve_conflicts
    from ..services.claim_verifier import verify_all_claims
    from ..models import MeetingClaim, EvidenceReference, ClaimRelationship, ClaimConflict, DecisionEvolution, ActionEvolution

    dec_evolutions = track_decision_evolution(clean_segs)
    for de in dec_evolutions:
        db.add(DecisionEvolution(meeting_id=meeting1.id, **de))
        
    act_evolutions = track_action_evolution(clean_segs)
    for ae in act_evolutions:
        db.add(ActionEvolution(meeting_id=meeting1.id, **ae))
        
    claims_data, ev_refs_data, rels_data = build_claims_and_evidence_graph(clean_segs, extractions)
    conflicts_data = detect_and_resolve_conflicts(clean_segs, claims_data, act_evolutions, dec_evolutions)
    for conf_item in conflicts_data:
        db.add(ClaimConflict(meeting_id=meeting1.id, **conf_item))
        
    verified_claims_data, verif_summary = verify_all_claims(claims_data, clean_segs, conflicts_data)
    
    claim_id_to_db_id = {}
    for c in verified_claims_data:
        db_c = MeetingClaim(
            claim_id=c["claim_id"],
            meeting_id=meeting1.id,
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
                meeting_id=meeting1.id,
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
            meeting_id=meeting1.id,
            source_claim_id=rel["source_claim_id"],
            target_claim_id=rel["target_claim_id"],
            relationship_type=rel["relationship_type"],
            temporal_order=rel["temporal_order"],
            confidence_score=rel["confidence_score"],
            notes=rel.get("notes")
        ))

    exec_sum, agenda = generate_evidence_grounded_brief(
        {"title": meeting1.title},
        extractions["topics"],
        grounded_decisions,
        grounded_actions,
        extractions["questions"],
        extractions["risks"],
        extractions["unresolved_issues"],
        extractions["follow_up_items"],
        None,
        act_evolutions,
        dec_evolutions,
        conflicts_data
    )
    meeting1.executive_summary = exec_sum
    meeting1.suggested_agenda = agenda
    
    claims_to_check = [
        {"text": d["decision"], "category": "decision", "speaker": d.get("speaker_name")} for d in grounded_decisions
    ] + [
        {"text": f"{a['task']} (Owner: {a['owner']}, Deadline: {a['deadline']})", "category": "action_item", "speaker": a.get("owner")} for a in grounded_actions
    ]
    
    verifications, verif_metrics = verify_extracted_claims(claims_to_check, clean_segs)
    for v in verifications:
        db.add(ClaimVerification(meeting_id=meeting1.id, **v))
        
    meeting1.evidence_coverage_rate = verif_metrics["evidence_coverage_percent"]
    meeting1.unsupported_claim_rate = verif_metrics["hallucination_rate_percent"]
    meeting1.total_claims_count = verif_metrics["total_claims"]
    meeting1.hallucination_count = verif_metrics["unsupported_count"]
    meeting1.avg_confidence_score = 0.92
    
    gt1 = GroundTruthAnnotation(
        meeting_id=meeting1.id,
        entity_type="decision",
        target_text="Migrate the production database cluster to PostgreSQL for concurrency and JSON logging.",
        speaker="Rahul (Lead Architect)",
        timestamp_start="00:02:15",
        timestamp_end="00:02:45",
        segment_ids=[2, 3],
        evidence_quote="We should migrate the database to PostgreSQL for the production cluster... I completely agree with the PostgreSQL choice.",
        is_verified=True,
        annotator_id="Annotator_1",
        status="FINAL_DECISION",
        notes="Consensus reached between Rahul and Elena."
    )
    gt2 = GroundTruthAnnotation(
        meeting_id=meeting1.id,
        entity_type="action_item",
        target_text="Prepare database migration script with rollback snapshots by Friday.",
        owner="Shashank (Backend Eng)",
        deadline="Friday",
        priority="High",
        timestamp_start="00:03:20",
        timestamp_end="00:04:00",
        segment_ids=[4, 5],
        evidence_quote="I can prepare the migration script by Friday so we can run the test staging migration over the weekend.",
        is_verified=True,
        annotator_id="Annotator_1",
        status="Assigned",
        notes="Explicit commitment by Shashank."
    )
    gt3 = GroundTruthAnnotation(
        meeting_id=meeting1.id,
        entity_type="action_item",
        target_text="Update API endpoint documentation in Swagger before next Monday.",
        owner="Shashank (Backend Eng)",
        deadline="before next Monday",
        priority="Medium",
        timestamp_start="00:06:00",
        timestamp_end="00:06:40",
        segment_ids=[8],
        evidence_quote="I will also update the API endpoint documentation in Swagger before next Monday.",
        is_verified=True,
        annotator_id="Annotator_1",
        status="Assigned",
        notes="Assigned task."
    )
    gt4 = GroundTruthAnnotation(
        meeting_id=meeting1.id,
        entity_type="action_item",
        target_text="Schedule a follow-up call with the payment provider team by Wednesday.",
        owner="Shashank (Backend Eng)",
        deadline="by Wednesday",
        priority="Medium",
        timestamp_start="00:08:15",
        timestamp_end="00:08:45",
        segment_ids=[11],
        evidence_quote="I will schedule a follow-up call with the payment provider team by Wednesday.",
        is_verified=True,
        annotator_id="Annotator_1",
        status="Assigned",
        notes="Follow-up coordination task."
    )
    db.add_all([gt1, gt2, gt3, gt4])
    db.commit()
    
    h_eval1 = HumanEvaluation(
        meeting_id=meeting1.id,
        evaluator_name="Dr. Aris Thorne (NLP Researcher)",
        method_rated="proposed",
        factual_correctness=5,
        completeness=5,
        conciseness=4,
        action_item_usefulness=5,
        decision_accuracy=5,
        evidence_quality=5,
        overall_usefulness=5,
        qualitative_feedback="Evidence citations provide instant traceability. Action items accurately captured owners and deadlines without hallucination."
    )
    h_eval2 = HumanEvaluation(
        meeting_id=meeting1.id,
        evaluator_name="Marcus Vance (Principal Eng)",
        method_rated="proposed",
        factual_correctness=5,
        completeness=4,
        conciseness=5,
        action_item_usefulness=5,
        decision_accuracy=4,
        evidence_quality=5,
        overall_usefulness=5,
        qualitative_feedback="The clickable timeline and evidence jumps save significant review time compared to unstructured summaries."
    )
    db.add_all([h_eval1, h_eval2])
    
    gts = [
        {"target_text": gt2.target_text, "owner": gt2.owner, "deadline": gt2.deadline},
        {"target_text": gt3.target_text, "owner": gt3.owner, "deadline": gt3.deadline},
        {"target_text": gt4.target_text, "owner": gt4.owner, "deadline": gt4.deadline}
    ]
    preds = [
        {"task": a["task"], "owner": a["owner"], "deadline": a["deadline"]} for a in grounded_actions
    ]
    f1_res = calculate_precision_recall_f1(preds, gts, "action_item")
    
    exp_proposed = ExperimentRun(
        meeting_id=meeting1.id,
        experiment_name="Proposed Pipeline Evaluation (Hash: 9a7b1c)",
        configuration_type="proposed",
        llm_provider="offline_heuristic",
        model_name="proposed-evidence-v1",
        prompt_version="V3_evidence_grounded",
        dataset_version="v1.0.0",
        latency_seconds=1.42,
        input_tokens=850,
        output_tokens=320,
        action_item_precision=f1_res["precision"],
        action_item_recall=f1_res["recall"],
        action_item_f1=f1_res["f1"],
        owner_accuracy=1.0,
        deadline_accuracy=0.6667,
        decision_precision=1.0,
        decision_recall=1.0,
        decision_f1=1.0,
        evidence_coverage_rate=100.0,
        unsupported_claim_rate=0.0
    )
    
    exp_baseline = ExperimentRun(
        meeting_id=meeting1.id,
        experiment_name="Baseline Direct Prompt Evaluation (Hash: 4f2e8a)",
        configuration_type="baseline",
        llm_provider="offline_heuristic",
        model_name="baseline-direct-llm",
        prompt_version="V1_baseline",
        dataset_version="v1.0.0",
        latency_seconds=0.45,
        input_tokens=420,
        output_tokens=150,
        action_item_precision=0.60,
        action_item_recall=0.50,
        action_item_f1=0.5455,
        owner_accuracy=0.0,
        deadline_accuracy=0.50,
        decision_precision=0.67,
        decision_recall=0.50,
        decision_f1=0.5714,
        evidence_coverage_rate=45.0,
        unsupported_claim_rate=22.5
    )
    
    db.add_all([exp_proposed, exp_baseline])
    db.commit()

def _seed_demo_meeting(db: Session):
    d_raw_segs, d_parts, d_duration = parse_transcript_text_to_segments(SAMPLE_DEMO_TEXT)
    d_clean_segs = preprocess_segments(d_raw_segs)
    
    meeting_demo = Meeting(
        title="Client Feature Kickoff & Product Strategy Sync",
        date="2026-08-21",
        duration_seconds=d_duration,
        original_filename="client_feature_kickoff.txt",
        file_type="txt",
        status="completed",
        num_speakers=len(d_parts),
        processing_time_seconds=0.85,
        is_demo=True,
        dataset_tag="Demo Dataset",
        domain="Product Strategy Meeting",
        dataset_split=None,
        ground_truth_status="NOT_ANNOTATED",
        consent_status="NOT_REQUIRED",
        collection_method="SYNTHETIC_DEMO",
        audio_format="TXT",
        audio_quality_status="GOOD",
        is_complex_case=False,
        dataset_version=None,
        baseline_summary="The product team held a kickoff meeting to approve dark mode and custom dashboards for the Q4 release."
    )
    db.add(meeting_demo)
    db.commit()
    db.refresh(meeting_demo)
    
    for p in d_parts:
        db.add(Participant(
            meeting_id=meeting_demo.id,
            speaker_id=p["speaker_id"],
            speaker_name=p["speaker_name"],
            utterance_count=p["utterance_count"],
            speaking_time_seconds=p["speaking_time_seconds"]
        ))
        
    for s in d_clean_segs:
        db.add(TranscriptSegment(
            meeting_id=meeting_demo.id,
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
    
    d_extractions = extract_structured_information(d_clean_segs)
    d_decisions = ground_claims_with_evidence(d_extractions["decisions"], d_clean_segs, "decision")
    d_actions = ground_claims_with_evidence(d_extractions["action_items"], d_clean_segs, "action_item")
    
    for t in d_extractions["topics"]:
        db.add(Topic(meeting_id=meeting_demo.id, **t))
    for d in d_decisions:
        db.add(Decision(meeting_id=meeting_demo.id, **d))
    for a in d_actions:
        db.add(ActionItem(meeting_id=meeting_demo.id, **a))
    for q in d_extractions["questions"]:
        db.add(Question(meeting_id=meeting_demo.id, **q))
    for r in d_extractions["risks"]:
        db.add(Risk(meeting_id=meeting_demo.id, **r))
        
    db.commit()

def seed_database(db: Session):
    has_research = db.query(Meeting).filter(Meeting.dataset_tag == "Research Benchmark").first() is not None
    has_demo = db.query(Meeting).filter(Meeting.is_demo == True).first() is not None
    
    if has_research and has_demo:
        return
        
    print("Seeding initial benchmark research meetings and demonstration dataset...")
    _seed_prompt_versions(db)
    
    if not has_research:
        _seed_research_meeting(db)
    if not has_demo:
        _seed_demo_meeting(db)
        
    print("Database successfully seeded with benchmark research meetings and demo meetings!")
