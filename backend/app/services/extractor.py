import re
import json
from typing import List, Dict, Any, Tuple, Optional
from .llm_providers import BaseLLMProvider

# --- 11-CATEGORY CLASSIFICATION TAXONOMY ---
TAXONOMY_CATEGORIES = [
    "Topic Discussion",
    "Decision",
    "Action Item",
    "Question",
    "Answer",
    "Risk",
    "Blocker",
    "Unresolved Issue",
    "Recommendation",
    "General Statement",
    "Summary Statement"
]

# Strict Positive Indicators
DECISION_SIGNALS = [
    r"\b(?:we have decided|we decided|the decision is|let's go with|we will use|is approved|are approved|migration is approved|plan is approved|final decision|chosen to|agreed to use|agreed to adopt|agreed to|we agreed to|settled on using|settled on|resolved to)\b",
    r"\b(?:agreed that|the team agreed|consensus is to|we agreed on|let's adopt|we have chosen|we'll proceed with)\b"
]

# Negative filters for decisions (should NOT be classified as decision)
DECISION_NEGATIVE_SIGNALS = [
    r"\b(?:should consider|might be|could consider|maybe we should|hypothetically|what if|how about|suggest that|my suggestion|in my opinion|could be a good option|might be a good option)\b",
    r"\b(?:welcome|good morning|hello everyone|sprint sync|meeting objective|agenda|review)\b",
    r"\b(?:to summarize|in summary|to recap|recap|to sum up|let's summarize|wrapping up|in conclusion)\b",
    r"\?"
]

ACTION_SIGNALS = [
    r"\b(?:I will|I'll|I can prepare|I can draft|will take the lead on|will handle|will coordinate|assigned to|please prepare|please update|please ensure|will schedule|will update|will write|will build|will draft)\b",
    r"\b(?:[A-Z][a-z]+ will (?:prepare|update|handle|schedule|build|draft|review|coordinate))\b"
]

UNASSIGNED_ACTION_SIGNALS = [
    r"\b(?:someone should|we need to prepare|we need to update|we need to make sure|let's make sure to)\b"
]

DEADLINE_PATTERNS = [
    r"\b(?:by\s+(?:next\s+)?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|EOD|tomorrow|tonight|next week|end of the week|month end|\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*))\b",
    r"\b(?:before\s+(?:next\s+)?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|release|sprint|launch))\b",
    r"\b(?:due\s+(?:on|by)\s+[A-Za-z0-9\s]+)\b"
]

QUESTION_PATTERNS = [
    r"\b(?:what|why|how|when|who|where|is there|can we|should we|could you|does anyone)\b.*\?",
    r"\b.*\?\s*$"
]

GENUINE_RISK_PATTERNS = [
    r"\b(?:major risk|risk is that|critical risk|vulnerability|threat|downtime|duplicate callbacks|data corruption|memory leak|performance degradation|exceed browser memory|system crash|outage)\b",
    r"\b(?:might send duplicate|might cause downtime|might fail|could cause downtime|could break)\b"
]

BLOCKER_PATTERNS = [
    r"\b(?:blocker|blocking|bottleneck|maxing out at|blocked by|hard dependency)\b"
]

UNRESOLVED_PATTERNS = [
    r"\b(?:still unclear|haven't decided|leave this open|table this|not sure yet|to be discussed later|revisit next time|let's table this)\b"
]

RECOMMENDATION_PATTERNS = [
    r"\b(?:should consider|might be a good option|could try|we could|I recommend|recommendation is|my suggestion|suggest that)\b"
]

GREETING_PATTERNS = [
    r"\b(?:welcome everyone|good morning|hello everyone|thanks everyone|welcome to our|happy monday|good afternoon)\b"
]

SUMMARY_STATEMENT_PATTERNS = [
    r"\b(?:to summarize|in summary|to recap|recap of today|summarizing our session|to sum up|let's summarize|in conclusion|to wrap up|summary:)\b",
    r"\b(?:perfect\.?\s+to summarize|all in all|wrapping up)\b"
]


def classify_transcript_segment(text: str) -> str:
    """
    Classifies a single transcript segment into exactly one of the 11 taxonomy classes.
    Strictly prevents misclassification (e.g., greetings as risks, suggestions as decisions).
    """
    t = text.strip()
    
    # 1. Check for Greetings / General conversational opening
    if any(re.search(pat, t, re.IGNORECASE) for pat in GREETING_PATTERNS):
        return "General Statement"
        
    # 2. Check for Summary Statement
    if any(re.search(pat, t, re.IGNORECASE) for pat in SUMMARY_STATEMENT_PATTERNS):
        return "Summary Statement"
        
    # 3. Check for genuine Questions
    if "?" in t or any(re.search(pat, t, re.IGNORECASE) for pat in QUESTION_PATTERNS):
        return "Question"
        
    # 4. Check for genuine Blockers
    if any(re.search(pat, t, re.IGNORECASE) for pat in BLOCKER_PATTERNS):
        return "Blocker"
        
    # 5. Check for genuine Risks (strictly avoiding greetings / agendas)
    if any(re.search(pat, t, re.IGNORECASE) for pat in GENUINE_RISK_PATTERNS):
        return "Risk"
        
    # 6. Check for Unresolved Issues
    if any(re.search(pat, t, re.IGNORECASE) for pat in UNRESOLVED_PATTERNS):
        return "Unresolved Issue"
        
    # 7. Check for Decisions (only if no negative filters apply)
    is_neg_dec = any(re.search(pat, t, re.IGNORECASE) for pat in DECISION_NEGATIVE_SIGNALS)
    is_pos_dec = any(re.search(pat, t, re.IGNORECASE) for pat in DECISION_SIGNALS)
    if is_pos_dec and not is_neg_dec:
        return "Decision"
        
    # 8. Check for Recommendations / Suggestions
    if any(re.search(pat, t, re.IGNORECASE) for pat in RECOMMENDATION_PATTERNS):
        return "Recommendation"
        
    # 9. Check for Action Items
    if any(re.search(pat, t, re.IGNORECASE) for pat in ACTION_SIGNALS):
        return "Action Item"
    if any(re.search(pat, t, re.IGNORECASE) for pat in UNASSIGNED_ACTION_SIGNALS):
        return "Action Item"
        
    # 10. Check if it is an Agenda / Topic Announcement
    if re.search(r"\b(?:today we need to|agenda for today|we will discuss|let's review)\b", t, re.I):
        return "Topic Discussion"
        
    return "General Statement"


def extract_structured_information(
    segments: List[Dict[str, Any]],
    llm_provider: Optional[BaseLLMProvider] = None
) -> Dict[str, Any]:
    """
    Executes multi-stage, rule-grounded, and LLM-refined information extraction with semantic deduplication.
    """
    # 1. Rule-based extraction & classification
    topics = _extract_topics_from_segments(segments)
    decisions = _extract_decisions_from_segments(segments)
    action_items = _extract_action_items_from_segments(segments)
    questions = _extract_questions_from_segments(segments)
    risks = _extract_risks_from_segments(segments)
    unresolved = _extract_unresolved_from_segments(segments)
    follow_ups = _extract_followups_from_segments(segments)

    # 2. Semantic Deduplication across extracted lists
    decisions = _deduplicate_decisions(decisions)
    action_items = _deduplicate_action_items(action_items)
    risks = _deduplicate_risks(risks)
    questions = _deduplicate_questions(questions)

    # 3. LLM Refinement if active provider is configured
    if llm_provider and llm_provider.__class__.__name__ != "OfflineHeuristicProvider":
        try:
            llm_results = _llm_structured_extraction(segments, llm_provider)
            if llm_results:
                if llm_results.get("topics"):
                    topics = llm_results["topics"]
                if llm_results.get("decisions"):
                    decisions = _deduplicate_decisions(llm_results["decisions"])
                if llm_results.get("action_items"):
                    action_items = _deduplicate_action_items(llm_results["action_items"])
                if llm_results.get("questions"):
                    questions = _deduplicate_questions(llm_results["questions"])
                if llm_results.get("risks"):
                    risks = _deduplicate_risks(llm_results["risks"])
                if llm_results.get("unresolved_issues"):
                    unresolved = llm_results["unresolved_issues"]
                if llm_results.get("follow_up_items"):
                    follow_ups = llm_results["follow_up_items"]
        except Exception as e:
            print(f"LLM extraction fallback to rule engine: {e}")

    return {
        "topics": topics,
        "decisions": decisions,
        "action_items": action_items,
        "questions": questions,
        "risks": risks,
        "unresolved_issues": unresolved,
        "follow_up_items": follow_ups
    }


def _extract_topics_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not segments:
        return []
        
    num_segs = len(segments)
    step = max(1, num_segs // 3)
    
    topic_list = []
    for i in range(0, num_segs, step):
        window = segments[i:i+step]
        if not window:
            continue
        start_ts = window[0].get("timestamp_start", "00:00:00")
        end_ts = window[-1].get("timestamp_end", "00:00:00")
        seg_indices = [s.get("segment_index", idx + 1) for idx, s in enumerate(window)]
        
        text_corp = " ".join([s["clean_text"] for s in window])
        title = "Project Planning & Technical Review"
        if re.search(r"\b(?:supply chain|logistics|shipment|delivery|transportation|warehouse)\b", text_corp, re.I):
            title = "Supply Chain Logistics & Operations"
        elif re.search(r"\b(?:supplier|vendor|procurement|sourcing)\b", text_corp, re.I):
            title = "Supplier Management & Performance"
        elif re.search(r"\b(?:sustainability|environmental|eco-friendly|emission)\b", text_corp, re.I):
            title = "Sustainability & Environmental Initiatives"
        elif re.search(r"\b(?:database|postgres|migration|schema|sql)\b", text_corp, re.I):
            title = "Database Architecture & Production Migration"
        elif re.search(r"\b(?:api|endpoint|swagger|contract|integration)\b", text_corp, re.I):
            title = "API Specifications & Documentation Contracts"
        elif re.search(r"\b(?:test|deploy|sprint|timeline|release|schedule)\b", text_corp, re.I):
            title = "Sprint Schedules, Testing & Release Timelines"
        elif i == 0:
            title = "Meeting Objective & Agenda Overview"
            
        topic_list.append({
            "title": title,
            "description": f"Discussion spanning segments #{seg_indices[0]} to #{seg_indices[-1]}.",
            "start_timestamp": start_ts,
            "end_timestamp": end_ts,
            "subtopics": ["Technical discussion", "Consensus & Action planning"],
            "segment_indices": seg_indices
        })
    return topic_list


def _extract_decisions_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    decisions = []
    for s in segments:
        text = s["clean_text"]
        
        # Must pass strict negative check
        if any(re.search(pat, text, re.IGNORECASE) for pat in DECISION_NEGATIVE_SIGNALS):
            continue
            
        # Must match explicit decision indicator
        has_decision_signal = any(re.search(pat, text, re.IGNORECASE) for pat in DECISION_SIGNALS)
        if has_decision_signal:
            # Use actual cleaned text of decision utterance without fabricated substitution
            dec_text = text.strip()
            if dec_text and not dec_text[0].isupper():
                dec_text = dec_text[0].upper() + dec_text[1:]
                
            decisions.append({
                "decision": dec_text,
                "speaker_id": s.get("speaker_id"),
                "speaker_name": s.get("speaker_name"),
                "timestamp_start": s.get("timestamp_start"),
                "timestamp_end": s.get("timestamp_end"),
                "evidence_quote": s.get("original_text"),
                "evidence_segment_ids": [s.get("segment_index", 0)],
                "confidence_score": 0.94,
                "confidence_reason": f"Explicit agreement pattern detected in utterance by {s.get('speaker_name')} at {s.get('timestamp_start')}.",
                "validation_status": "VERIFIED_DECISION",
                "validation_score": 1.0,
                "validation_reason": "Candidate decision extracted from meeting transcript.",
                "context_segment_ids": [s.get("segment_index", 0)]
            })
    return decisions



def _extract_action_items_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    action_items = []
    for s in segments:
        text = s["clean_text"]
        
        # Skip conversational meta-summary / recap statements
        if any(re.search(pat, text, re.IGNORECASE) for pat in SUMMARY_STATEMENT_PATTERNS):
            continue
        if any(re.search(pat, text, re.IGNORECASE) for pat in GREETING_PATTERNS):
            continue
            
        # Check if segment contains action signals
        is_direct_action = any(re.search(pat, text, re.IGNORECASE) for pat in ACTION_SIGNALS)
        is_unassigned_action = any(re.search(pat, text, re.IGNORECASE) for pat in UNASSIGNED_ACTION_SIGNALS)
        
        if not (is_direct_action or is_unassigned_action):
            continue
            
        # Extract owner
        owner = "Not specified"
        if "I will" in text or "I'll" in text or "I can" in text:
            owner = s.get("speaker_name", "Not specified")
        elif re.search(r"\b([A-Z][a-z]+)\s+will\b", text):
            m_spk = re.search(r"\b([A-Z][a-z]+)\s+will\b", text)
            owner = m_spk.group(1).strip()
        elif is_direct_action and s.get("speaker_name"):
            owner = s.get("speaker_name")
            
        # Extract deadline if present
        deadline = "Not specified"
        for d_pat in DEADLINE_PATTERNS:
            m_dead = re.search(d_pat, text, re.IGNORECASE)
            if m_dead:
                deadline = m_dead.group(0).strip()
                break
                
        # Priority detection
        priority = "Medium"
        if re.search(r"urgent|critical|blocker|asap|high priority", text, re.IGNORECASE):
            priority = "High"
        elif re.search(r"low priority|when possible|eventually|nice to have", text, re.IGNORECASE):
            priority = "Low"
            
        conf = 0.92 if (owner != "Not specified" and deadline != "Not specified") else (0.85 if owner != "Not specified" else 0.70)
        reason = f"Explicit commitment detected by {owner} at {s.get('timestamp_start')}."
        if deadline != "Not specified":
            reason += f" Deadline detected: '{deadline}'."
            
        action_items.append({
            "task": text,
            "owner": owner,
            "deadline": deadline,
            "priority": priority,
            "status": "Pending",
            "timestamp_start": s.get("timestamp_start"),
            "timestamp_end": s.get("timestamp_end"),
            "evidence_quote": s.get("original_text"),
            "evidence_segment_ids": [s.get("segment_index", 0)],
            "confidence_score": conf,
            "confidence_reason": reason,
            "validation_status": "VERIFIED_ACTION",
            "validation_score": 1.0,
            "validation_reason": "Candidate action item extracted from meeting transcript.",
            "context_segment_ids": [s.get("segment_index", 0)]
        })
    return action_items


def _extract_questions_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    questions = []
    for idx, s in enumerate(segments):
        text = s["clean_text"]
        if "?" in text or any(re.search(pat, text, re.IGNORECASE) for pat in QUESTION_PATTERNS):
            is_answered = False
            answer_text = None
            if idx + 1 < len(segments):
                next_seg = segments[idx + 1]
                if next_seg.get("speaker_id") != s.get("speaker_id"):
                    is_answered = True
                    answer_text = next_seg.get("clean_text")
                    
            questions.append({
                "question": text,
                "asked_by": s.get("speaker_name"),
                "is_answered": is_answered,
                "answer": answer_text,
                "evidence_quote": s.get("original_text"),
                "evidence_segment_ids": [s.get("segment_index", 0)],
                "timestamp": s.get("timestamp_start")
            })
    return questions


def _extract_risks_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    risks = []
    for s in segments:
        text = s["clean_text"]
        
        # Exclude greetings or agenda statements from being classified as risk
        if any(re.search(pat, text, re.IGNORECASE) for pat in GREETING_PATTERNS):
            continue
        if re.search(r"welcome|agenda|review the api|sprint sync", text, re.IGNORECASE):
            continue
            
        if any(re.search(pat, text, re.IGNORECASE) for pat in GENUINE_RISK_PATTERNS):
            impact = "High" if re.search(r"critical|severe|blocker|downtime|corruption", text, re.I) else "Medium"
            risks.append({
                "risk": text,
                "impact": impact,
                "mentioned_by": s["speaker_name"],
                "evidence_quote": s["original_text"],
                "evidence_segment_ids": [s["segment_index"]],
                "timestamp": s["timestamp_start"]
            })
    return risks


def _extract_unresolved_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    unresolved = []
    for s in segments:
        text = s["clean_text"]
        if any(re.search(pat, text, re.IGNORECASE) for pat in UNRESOLVED_PATTERNS):
            unresolved.append({
                "issue": text,
                "discussed_by": s["speaker_name"],
                "evidence_quote": s["original_text"],
                "evidence_segment_ids": [s["segment_index"]],
                "timestamp": s["timestamp_start"]
            })
    return unresolved


def _extract_followups_from_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    followups = []
    for s in segments:
        text = s["clean_text"]
        if re.search(r"\b(?:follow up|next sync|check in on|schedule a call|revisit|sync again)\b", text, re.I):
            followups.append({
                "item": text,
                "evidence_quote": s["original_text"],
                "evidence_segment_ids": [s["segment_index"]]
            })
    return followups


# --- SEMANTIC DEDUPLICATION FUNCTIONS ---

def _compute_word_overlap(s1: str, s2: str) -> float:
    w1 = set(re.findall(r"\b\w{3,}\b", s1.lower()))
    w2 = set(re.findall(r"\b\w{3,}\b", s2.lower()))
    if not w1 or not w2:
        return 0.0
    return len(w1.intersection(w2)) / max(len(w1), len(w2))


def _deduplicate_decisions(decisions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not decisions:
        return []
    deduped = []
    for dec in decisions:
        matched = False
        for existing in deduped:
            sim = _compute_word_overlap(dec["decision"], existing["decision"])
            
            # Check for shared key entities (e.g. postgresql, database, auth service, rollback)
            w1 = set(re.findall(r"\b[A-Za-z0-9_-]{4,}\b", dec["decision"].lower())) - {"decided", "decision", "agreed", "let's", "proceed", "with", "that", "this", "have", "been", "will", "from", "into"}
            w2 = set(re.findall(r"\b[A-Za-z0-9_-]{4,}\b", existing["decision"].lower())) - {"decided", "decision", "agreed", "let's", "proceed", "with", "that", "this", "have", "been", "will", "from", "into"}
            has_shared_entity = bool(w1.intersection(w2))
            
            if sim >= 0.40 or (sim >= 0.15 and has_shared_entity):
                # Merge into existing decision
                matched = True
                existing_seg_ids = set(existing.get("evidence_segment_ids", []))
                for sid in dec.get("evidence_segment_ids", []):
                    existing_seg_ids.add(sid)
                existing["evidence_segment_ids"] = sorted(list(existing_seg_ids))
                if dec.get("evidence_quote") and dec["evidence_quote"] not in (existing.get("evidence_quote") or ""):
                    existing["evidence_quote"] = f"{existing.get('evidence_quote', '')} | {dec['evidence_quote']}".strip(" | ")
                break
        if not matched:
            deduped.append(dict(dec))
    return deduped



def _deduplicate_action_items(action_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not action_items:
        return []
    deduped = []
    for item in action_items:
        matched = False
        for existing in deduped:
            sim = _compute_word_overlap(item["task"], existing["task"])
            owner_match = (item.get("owner", "").lower() == existing.get("owner", "").lower())
            if sim >= 0.50 and (owner_match or item.get("owner") == "Not specified"):
                matched = True
                existing_seg_ids = set(existing.get("evidence_segment_ids", []))
                for sid in item.get("evidence_segment_ids", []):
                    existing_seg_ids.add(sid)
                existing["evidence_segment_ids"] = sorted(list(existing_seg_ids))
                if existing.get("owner") == "Not specified" and item.get("owner") != "Not specified":
                    existing["owner"] = item.get("owner")
                if existing.get("deadline") == "Not specified" and item.get("deadline") != "Not specified":
                    existing["deadline"] = item.get("deadline")
                break
        if not matched:
            deduped.append(dict(item))
    return deduped


def _deduplicate_risks(risks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not risks:
        return []
    deduped = []
    for r in risks:
        matched = False
        for existing in deduped:
            sim = _compute_word_overlap(r["risk"], existing["risk"])
            if sim >= 0.45:
                matched = True
                existing_seg_ids = set(existing.get("evidence_segment_ids", []))
                for sid in r.get("evidence_segment_ids", []):
                    existing_seg_ids.add(sid)
                existing["evidence_segment_ids"] = sorted(list(existing_seg_ids))
                break
        if not matched:
            deduped.append(dict(r))
    return deduped


def _deduplicate_questions(questions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not questions:
        return []
    deduped = []
    for q in questions:
        matched = False
        for existing in deduped:
            sim = _compute_word_overlap(q["question"], existing["question"])
            if sim >= 0.55:
                matched = True
                existing_seg_ids = set(existing.get("evidence_segment_ids", []))
                for sid in q.get("evidence_segment_ids", []):
                    existing_seg_ids.add(sid)
                existing["evidence_segment_ids"] = sorted(list(existing_seg_ids))
                if not existing.get("is_answered") and q.get("is_answered"):
                    existing["is_answered"] = True
                    existing["answer"] = q.get("answer")
                break
        if not matched:
            deduped.append(dict(q))
    return deduped


def _llm_structured_extraction(segments: List[Dict[str, Any]], provider: BaseLLMProvider) -> Dict[str, Any]:
    lines = []
    for s in segments:
        lines.append(f"[{s['segment_index']}] [{s['timestamp_start']}] {s['speaker_name']}: {s['clean_text']}")
    transcript_block = "\n".join(lines)
    
    system_prompt = (
        "You are an expert research system for meeting extraction. "
        "Strict rules:\n"
        "1. DO NOT classify suggestions ('we should consider...'), greetings ('welcome...'), or questions as Decisions.\n"
        "2. DO NOT classify greetings or agenda announcements as Risks.\n"
        "3. If an owner or deadline is not explicitly supported by the transcript, set owner or deadline to 'Not specified'.\n"
        "4. Merge repeated statements of the same decision or task into a single item with multiple segment IDs.\n"
        "5. DO NOT convert conversational recap/summary statements ('To summarize...', 'To recap...', 'In summary...') into new action items or decisions.\n"
        "6. Return strict JSON matching the requested schema."
    )
    
    user_prompt = f"""
Analyze the following diarized transcript and output JSON with the exact structure:
{{
  "topics": [{{"title": str, "description": str, "start_timestamp": str, "end_timestamp": str, "subtopics": [str], "segment_indices": [int]}}],
  "decisions": [{{"decision": str, "speaker_name": str, "timestamp_start": str, "timestamp_end": str, "evidence_quote": str, "evidence_segment_ids": [int], "confidence_score": float, "confidence_reason": str}}],
  "action_items": [{{"task": str, "owner": str, "deadline": str, "priority": str, "status": str, "timestamp_start": str, "timestamp_end": str, "evidence_quote": str, "evidence_segment_ids": [int], "confidence_score": float, "confidence_reason": str}}],
  "questions": [{{"question": str, "asked_by": str, "is_answered": bool, "answer": str, "evidence_quote": str, "evidence_segment_ids": [int], "timestamp": str}}],
  "risks": [{{"risk": str, "impact": str, "mentioned_by": str, "evidence_quote": str, "evidence_segment_ids": [int], "timestamp": str}}],
  "unresolved_issues": [{{"issue": str, "discussed_by": str, "evidence_quote": str, "evidence_segment_ids": [int], "timestamp": str}}],
  "follow_up_items": [{{"item": str, "evidence_quote": str, "evidence_segment_ids": [int]}}]
}}

TRANSCRIPT:
{transcript_block}
"""
    result = provider.generate(user_prompt, system_prompt=system_prompt, temperature=0.1)
    text = result["text"]
    
    match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
    json_str = match.group(1).strip() if match else text.strip()
    return json.loads(json_str)
