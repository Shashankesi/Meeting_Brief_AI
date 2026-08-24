from typing import Dict, Any, List, Optional, Tuple
from .llm_providers import BaseLLMProvider

def generate_evidence_grounded_brief(
    meeting_meta: Dict[str, Any],
    topics: List[Dict[str, Any]],
    decisions: List[Dict[str, Any]],
    action_items: List[Dict[str, Any]],
    questions: List[Dict[str, Any]],
    risks: List[Dict[str, Any]],
    unresolved: List[Dict[str, Any]],
    follow_ups: List[Dict[str, Any]],
    llm_provider: Optional[BaseLLMProvider] = None,
    action_evolutions: Optional[List[Dict[str, Any]]] = None,
    decision_evolutions: Optional[List[Dict[str, Any]]] = None,
    conflicts: Optional[List[Dict[str, Any]]] = None
) -> Tuple[str, str]:
    """
    Generates:
    1. A structured evidence-grounded executive summary categorized into:
       - Meeting Objective
       - Key Outcomes
       - Decisions (Meeting-derived facts & verified consensus)
       - Action Items (Meeting-derived facts with chronological deadline/owner evolution)
       - Open Issues & Unresolved Conflicts
       - Risks
    2. A distinct AI-recommended next meeting agenda clearly labeled as AI-generated recommendation.
    """
    title = meeting_meta.get("title", "Project Review & Strategy Session")
    
    # 1. Objective
    unique_topics = []
    if topics:
        for t in topics:
            t_title = t.get("title")
            if t_title and t_title not in unique_topics:
                unique_topics.append(t_title)
    top_topics_str = ", ".join(unique_topics[:2]) if unique_topics else "project milestones and technical deliverables"
    objective = f"The primary objective of this meeting was to review {top_topics_str} and establish technical consensus on production deliverables."
    
    # 2. Key Outcomes
    outcomes = []
    if decision_evolutions:
        for de in decision_evolutions:
            if de.get("status") == "FINAL_DECISION":
                outcomes.append(f"Reached verified consensus: {de.get('final_decision')}")
    elif decisions:
        outcomes.append(f"Reached consensus on key architectural decisions: {decisions[0].get('decision')}")
        
    if action_evolutions:
        outcomes.append(f"Committed to {len(action_evolutions)} verifiable action deliverables across the engineering team.")
    elif action_items:
        outcomes.append(f"Committed to {len(action_items)} verifiable action deliverables across the engineering team.")
        
    if risks:
        outcomes.append(f"Identified {len(risks)} operational risk factors requiring mitigation and contingency planning.")
    if unresolved:
        outcomes.append(f"Documented {len(unresolved)} open items for subsequent technical sync.")
    if not outcomes:
        outcomes.append("Reviewed current project progress and sprint deliverables.")
        outcomes.append("Aligned team members on upcoming milestones.")

    # 3. Decisions List (Using verified evolution if available)
    dec_lines = []
    if decision_evolutions:
        for de in decision_evolutions:
            status_note = f" *(Status: {de.get('status')})*" if de.get('status') != 'FINAL_DECISION' else ""
            dec_lines.append(f"- **[Meeting-derived fact]** {de.get('final_decision')}{status_note}")
    elif decisions:
        for d in decisions:
            spk = f" (Consensus: {d.get('speaker_name')})" if d.get('speaker_name') else ""
            dec_lines.append(f"- **[Meeting-derived fact]** {d.get('decision')}{spk}")
    if not dec_lines:
        dec_lines.append("- *No formal decisions recorded in this session.*")

    # 4. Action Items List (incorporating evolution notes and amendments)
    act_lines = []
    if action_evolutions:
        for ae in action_evolutions:
            owner = ae.get('owner', 'Not specified')
            dead = ae.get('current_deadline', 'Not specified')
            evo_note = ""
            if ae.get('status') == 'Updated' and ae.get('original_deadline') != ae.get('current_deadline'):
                evo_note = f" *(Note: Deadline was amended from {ae.get('original_deadline')} to {ae.get('current_deadline')} during meeting)*"
            elif ae.get('status') == 'Owner_Conflict':
                evo_note = " *(⚠️ Conflict: Multiple owners proposed with no final resolution)*"
            act_lines.append(f"- **[Meeting-derived fact]** {ae.get('task_identity')} — **Owner**: {owner} | **Current Deadline**: {dead}{evo_note}")
    elif action_items:
        for a in action_items:
            owner = a.get('owner', 'Not specified')
            deadline = a.get('deadline', 'Not specified')
            act_lines.append(f"- **[Meeting-derived fact]** {a.get('task')} — **Owner**: {owner} | **Deadline**: {deadline}")
    if not act_lines:
        act_lines.append("- *No action items assigned during this session.*")

    # 5. Open Issues & Unresolved Conflicts
    open_lines = []
    if conflicts:
        for conf in conflicts:
            if conf.get('resolution_status') == 'UNRESOLVED':
                open_lines.append(f"- ⚠️ **[Unresolved Conflict]** {conf.get('description')} ({conf.get('resolution_reason', 'No final consensus')})")
    for u in unresolved:
        open_lines.append(f"- {u.get('issue')}")
    if not open_lines:
        open_lines.append("- *None noted.*")

    # 6. Risks
    risk_lines = []
    for r in risks:
        impact = f" (Impact: {r.get('impact')})" if r.get('impact') else ""
        risk_lines.append(f"- {r.get('risk')}{impact}")
    if not risk_lines:
        risk_lines.append("- *No critical risks raised.*")

    # Assemble Structured Executive Summary
    exec_summary = (
        f"### Meeting Objective\n{objective}\n\n"
        f"### Key Outcomes\n" + "\n".join([f"- {o}" for o in outcomes]) + "\n\n"
        f"### Decisions\n" + "\n".join(dec_lines) + "\n\n"
        f"### Action Items\n" + "\n".join(act_lines) + "\n\n"
        f"### Open Issues\n" + "\n".join(open_lines) + "\n\n"
        f"### Risks\n" + "\n".join(risk_lines)
    ).strip()


    # Build Suggested Agenda (AI-Generated Recommendations)
    agenda_items = []
    if conflicts:
        for conf in conflicts:
            if conf.get('resolution_status') == 'UNRESOLVED':
                agenda_items.append(f"Resolve conflict: {conf.get('description')}")
    if unresolved:
        for u in unresolved:
            agenda_items.append(f"Review unresolved issue: {u.get('issue')}")
    if follow_ups:
        for f in follow_ups:
            agenda_items.append(f"Follow up on: {f.get('item')}")
    if not agenda_items:
        agenda_items = [
            "Review progress on assigned action items and upcoming deadlines.",
            "Evaluate database and production staging status.",
            "Identify new blockers or dependencies for upcoming sprint."
        ]
        
    suggested_agenda = (
        "### ⚠️ AI-Generated Recommendation (Not a recorded meeting decision)\n\n"
        + "\n".join([f"1. **{item}** *(AI Recommendation)*" for item in agenda_items])
    )
    
    # If active external LLM provider is present, refine summary structure
    if llm_provider and llm_provider.__class__.__name__ != "OfflineHeuristicProvider":
        try:
            prompt = f"""
Given the following verified structured meeting extractions and evolution states:
Topics: {[t.get('title') for t in topics]}
Decisions: {[d.get('decision') for d in decisions]}
Action Items: {[{'task': a.get('task'), 'owner': a.get('owner'), 'deadline': a.get('deadline')} for a in action_items]}
Risks: {[r.get('risk') for r in risks]}
Unresolved: {[u.get('issue') for u in unresolved]}

Format a structured executive summary with EXACTLY these Markdown sections:
### Meeting Objective
(1-2 sentences)

### Key Outcomes
(3-5 bullet points)

### Decisions
(Bullet list with **[Meeting-derived fact]** prefix)

### Action Items
(Bullet list with task, owner, deadline, and evolution notes)

### Open Issues
(Short bullet list with conflict warnings if present)

### Risks
(Short bullet list)

STRICT RULES:
1. Ground every sentence in the provided extractions only.
2. Do NOT copy verbatim conversational filler. Summarize factually.
3. If an owner or deadline is unstated, write 'Not specified'.
"""
            res = llm_provider.generate(prompt, temperature=0.1)
            if res and res.get("text") and "### Meeting Objective" in res.get("text", ""):
                exec_summary = res["text"].strip()
        except Exception as e:
            print(f"LLM brief refinement fallback: {e}")
            
    return exec_summary, suggested_agenda
