import re
from typing import List, Dict, Any, Tuple, Optional

# --- Actionability Status Constants ---
STATUS_VERIFIED_ACTION = "VERIFIED_ACTION"
STATUS_LIKELY_ACTION = "LIKELY_ACTION"
STATUS_NEEDS_REVIEW = "NEEDS_REVIEW"
STATUS_REJECTED_CONVERSATIONAL = "REJECTED_CONVERSATIONAL"
STATUS_REJECTED_META_COMMENTARY = "REJECTED_META_COMMENTARY"
STATUS_REJECTED_HYPOTHETICAL = "REJECTED_HYPOTHETICAL"
STATUS_REJECTED_QUESTION = "REJECTED_QUESTION"
STATUS_REJECTED_SUGGESTION = "REJECTED_SUGGESTION"

# --- Decision Status Constants ---
STATUS_VERIFIED_DECISION = "VERIFIED_DECISION"
STATUS_LIKELY_DECISION = "LIKELY_DECISION"
STATUS_DECISION_NEEDS_REVIEW = "NEEDS_REVIEW"
STATUS_REJECTED_DISCUSSION = "REJECTED_DISCUSSION"
STATUS_REJECTED_DECISION_QUESTION = "REJECTED_QUESTION"
STATUS_REJECTED_DECISION_SUGGESTION = "REJECTED_SUGGESTION"

# --- Regex Patterns for Action Item Evaluation ---
META_COMMENTARY_PATTERNS = [
    r"\b(?:was going to mention|going to mention|type this in here|type in here|put a note in there|put a note in|verbalize and then|verbalize|say more and then|finish writing|admit this at times|lessen the urgency|close the issue accordingly|move on|move to the next|share my screen|share screen|unmute myself|mute myself|turn on video|stop sharing|take notes|taking notes)\b",
    r"\b(?:i will move on|i will close the issue|i'll type this|i'll put a note|i'll verbalize|i'll say more|i'll write this down in the doc|in the chat|in the agenda document)\b"
]

SOCIAL_CONVERSATIONAL_PATTERNS = [
    r"\b(?:hoping to celebrate|hope to celebrate|celebrate him|celebrate her|celebrate them|happy birthday|congratulate|congratulations|see you at lunch|grab coffee|nice to see|how are you|weekend was|have a great weekend)\b",
    r"\b(?:welcome to the team|good to have you|shout out to|shoutout to|cheers|thanks for joining)\b"
]

HYPOTHETICAL_PATTERNS = [
    r"\b(?:what if|hypothetically|suppose that|supposing|in theory|if we were to|imagine if|if somehow|just imagining|in an ideal world)\b"
]

QUESTION_PATTERNS = [
    r"\b(?:should we|can we|could someone|would it be possible|do we need to|is someone going to|who will|shall we|are we going to)\b",
    r"\?\s*$"
]

SUGGESTION_PATTERNS = [
    r"\b(?:we should consider|should consider|maybe we should|maybe we can|perhaps we could|it might be good to|could try to|i suggest that|my suggestion is|would recommend considering|it would be nice if)\b"
]

PAST_INTENTION_PATTERNS = [
    r"\b(?:i was going to|i meant to|i had planned to|i was planning to|we were thinking of|originally intended to)\b"
]

CONCRETE_OPERATIONAL_TASKS = [
    r"\b(?:send|draft|prepare|write|create|update|implement|deploy|review|schedule|fix|test|build|deliver|publish|refactor|benchmark|merge|reproduce|configure|document|verify|finalize|coordinate|organize|align|present|share)\b"
]

EXPLICIT_COMMITMENT_VERBS = [
    r"\b(?:i will|i'll|i can|will take the lead|will handle|will lead|will coordinate|will prepare|will send|will draft|will write|will build|will implement|will review|will schedule|will update|committed to|taking ownership of)\b",
    r"\b(?:[A-Z][a-z]+ will (?:take|handle|lead|coordinate|prepare|send|draft|write|build|implement|review|schedule|update))\b"
]

DEADLINE_EXPLICIT_PATTERNS = [
    r"\b(?:by\s+(?:next\s+)?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|EOD|tomorrow|tonight|next week|end of the week|month end|\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*|\d{1,2}/\d{1,2}(?:/\d{2,4})?))\b",
    r"\b(?:before\s+(?:the\s+)?(?:release|sprint|launch|deadline|sync|meeting|deployment|demo|next week))\b",
    r"\b(?:due\s+(?:on|by)\s+[A-Za-z0-9\s]+)\b",
    r"\b(?:today|tomorrow|by end of day)\b"
]

# --- Decision Verification Patterns ---
DECISION_EXPLICIT_PATTERNS = [
    r"\b(?:we agreed to|we agreed that|we decided to|we have decided|the decision is to|agreed on using|agreed on adopting|approved the|is approved|plan is approved|consensus is to|settled on|resolved to|team agreed to|decision has been made)\b",
    r"\b(?:we will officially use|we will proceed with|let's adopt|let's go with)\b"
]

DECISION_DISCUSSION_PATTERNS = [
    r"\b(?:i think|i feel|in my opinion|my view is|personally|i believe|it seems like|maybe|could be|might be|what do you think)\b"
]


def extract_context_window(
    segments: List[Dict[str, Any]],
    candidate_seg_idx: int,
    window_size: int = 2
) -> List[Dict[str, Any]]:
    """
    Returns candidate segment surrounded by previous and next window_size segments.
    Does not mutate the original segments.
    """
    target_pos = None
    for idx, s in enumerate(segments):
        if s.get("segment_index") == candidate_seg_idx:
            target_pos = idx
            break
            
    if target_pos is None:
        return []
        
    start_pos = max(0, target_pos - window_size)
    end_pos = min(len(segments), target_pos + window_size + 1)
    return segments[start_pos:end_pos]


def validate_owner(raw_task: str, speaker_name: Optional[str]) -> str:
    """
    Strictly validates the task owner.
    Never hallucinates or guesses from unrelated context.
    Returns explicit name or 'Not specified'.
    """
    # 1. Check for named third-person commitment (e.g. "Rahul will prepare...")
    m_name = re.search(r"\b([A-Z][a-z]{2,15})\s+will\s+(?:prepare|update|send|draft|handle|schedule|build|review|deploy|write)\b", raw_task)
    if m_name:
        found_name = m_name.group(1).strip()
        # Avoid common non-names that start with capital letters
        if found_name.lower() not in {"someone", "everyone", "nobody", "today", "tomorrow", "this", "that", "there", "which", "what", "where"}:
            return found_name
            
    # 2. Check for explicit first-person commitment with identified speaker
    if re.search(r"\b(?:I will|I'll|I can|I'm going to)\b", raw_task, re.IGNORECASE):
        if speaker_name and speaker_name.strip() and speaker_name.lower() not in {"unknown", "speaker", "none", "not specified"}:
            return speaker_name.strip()
            
    return "Not specified"


def validate_deadline(raw_task: str) -> str:
    """
    Strictly extracts explicitly stated deadlines.
    Returns specific deadline string or 'Not specified'.
    """
    for d_pat in DEADLINE_EXPLICIT_PATTERNS:
        m = re.search(d_pat, raw_task, re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return "Not specified"


def validate_action_item(
    candidate: Dict[str, Any],
    all_segments: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Performs comprehensive multi-factor semantic commitment validation on candidate Action Item.
    Calculates validation_score, validation_status, validation_reason, validated owner and deadline.
    """
    task_text = candidate.get("task", "").strip()
    speaker = candidate.get("owner") or candidate.get("speaker_name") or "Not specified"
    seg_idx = candidate.get("evidence_segment_ids", [0])[0] if candidate.get("evidence_segment_ids") else 0
    
    # Retrieve context window
    context_segments = extract_context_window(all_segments or [], seg_idx, window_size=2)
    context_ids = [s.get("segment_index", 0) for s in context_segments]
    
    # 1. Negative Filter Checks (High Priority Rejection)
    # 1a. Meta Commentary / In-meeting Narration
    if any(re.search(pat, task_text, re.IGNORECASE) for pat in META_COMMENTARY_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_META_COMMENTARY,
            "validation_score": 0.10,
            "validation_reason": "Contains in-meeting narration or meta-commentary rather than an operational project deliverable.",
            "owner": "Not specified",
            "deadline": "Not specified",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 1b. Social / Personal Conversation
    if any(re.search(pat, task_text, re.IGNORECASE) for pat in SOCIAL_CONVERSATIONAL_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_CONVERSATIONAL,
            "validation_score": 0.10,
            "validation_reason": "Contains social/personal conversation rather than an operational meeting commitment.",
            "owner": "Not specified",
            "deadline": "Not specified",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 1c. Questions
    if "?" in task_text or any(re.search(pat, task_text, re.IGNORECASE) for pat in QUESTION_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_QUESTION,
            "validation_score": 0.15,
            "validation_reason": "Phrased as an inquiry or question rather than a committed action deliverable.",
            "owner": "Not specified",
            "deadline": "Not specified",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 1d. Hypotheticals
    if any(re.search(pat, task_text, re.IGNORECASE) for pat in HYPOTHETICAL_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_HYPOTHETICAL,
            "validation_score": 0.20,
            "validation_reason": "Phrased as a hypothetical scenario without binding operational commitment.",
            "owner": "Not specified",
            "deadline": "Not specified",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 1e. Past Intention
    if any(re.search(pat, task_text, re.IGNORECASE) for pat in PAST_INTENTION_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_CONVERSATIONAL,
            "validation_score": 0.20,
            "validation_reason": "Describes past intention or discarded idea rather than future operational commitment.",
            "owner": "Not specified",
            "deadline": "Not specified",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }

    # 1f. Suggestions without commitment
    if any(re.search(pat, task_text, re.IGNORECASE) for pat in SUGGESTION_PATTERNS):
        # If it has a suggestion signal, check if it also has a strong explicit commitment verb
        has_strong_commit = any(re.search(pat, task_text, re.IGNORECASE) for pat in EXPLICIT_COMMITMENT_VERBS)
        if not has_strong_commit:
            return {
                "validation_status": STATUS_REJECTED_SUGGESTION,
                "validation_score": 0.35,
                "validation_reason": "Phrased as an exploratory suggestion or recommendation rather than a confirmed action item.",
                "owner": "Not specified",
                "deadline": "Not specified",
                "context_segment_ids": context_ids,
                "is_accepted": False
            }

    # 2. Multi-factor Positive Scoring
    score = 0.0
    factors = []
    
    # 2a. Explicit commitment signal
    has_commit = any(re.search(pat, task_text, re.IGNORECASE) for pat in EXPLICIT_COMMITMENT_VERBS)
    if has_commit:
        score += 0.35
        factors.append("explicit commitment verb")
    else:
        score += 0.10
        
    # 2b. Concrete operational task presence
    has_task = any(re.search(pat, task_text, re.IGNORECASE) for pat in CONCRETE_OPERATIONAL_TASKS)
    if has_task:
        score += 0.30
        factors.append("concrete operational action verb")
        
    # 2c. Responsible actor identified
    owner = validate_owner(task_text, speaker)
    if owner != "Not specified":
        score += 0.20
        factors.append(f"responsible owner identified ({owner})")
        
    # 2d. Explicit deadline identified
    deadline = validate_deadline(task_text)
    if deadline != "Not specified":
        score += 0.15
        factors.append(f"explicit deadline ({deadline})")
        
    # 3. Contextual Confirmation Check
    if context_segments:
        context_text = " ".join([s.get("clean_text", "") for s in context_segments])
        if re.search(r"\b(?:sounds good|agreed|perfect|got it|will do|assigned|makes sense)\b", context_text, re.IGNORECASE):
            score += 0.05
            factors.append("surrounding conversational agreement")
            
    score = min(1.0, round(score, 2))
    
    # 4. State Assignment
    if score >= 0.70 and has_task:
        status = STATUS_VERIFIED_ACTION
        reason = f"Verified operational commitment with {', '.join(factors)}."
        is_accepted = True
    elif score >= 0.50 and has_task:
        status = STATUS_LIKELY_ACTION
        reason = f"Likely action deliverable with {', '.join(factors)}."
        is_accepted = True
    elif score >= 0.35:
        status = STATUS_NEEDS_REVIEW
        reason = "Potential action item detected but commitment or task specifics require human review."
        is_accepted = False
    else:
        status = STATUS_REJECTED_CONVERSATIONAL
        reason = "Lacks concrete operational task or binding future commitment."
        is_accepted = False
        
    return {
        "validation_status": status,
        "validation_score": score,
        "validation_reason": reason,
        "owner": owner,
        "deadline": deadline,
        "context_segment_ids": context_ids,
        "is_accepted": is_accepted
    }


def validate_decision(
    candidate: Dict[str, Any],
    all_segments: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Performs strict semantic verification on candidate Decisions.
    Differentiates verified team consensus from opinions, discussions, and proposals.
    """
    decision_text = candidate.get("decision", "").strip()
    seg_idx = candidate.get("evidence_segment_ids", [0])[0] if candidate.get("evidence_segment_ids") else 0
    
    context_segments = extract_context_window(all_segments or [], seg_idx, window_size=2)
    context_ids = [s.get("segment_index", 0) for s in context_segments]
    
    # 1. Negative Filter: Questions
    if "?" in decision_text or any(re.search(pat, decision_text, re.IGNORECASE) for pat in QUESTION_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_DECISION_QUESTION,
            "validation_score": 0.10,
            "validation_reason": "Phrased as a question rather than a resolved decision.",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 2. Negative Filter: Exploratory Suggestions
    if any(re.search(pat, decision_text, re.IGNORECASE) for pat in SUGGESTION_PATTERNS):
        return {
            "validation_status": STATUS_REJECTED_DECISION_SUGGESTION,
            "validation_score": 0.25,
            "validation_reason": "Represents an exploratory proposal or suggestion rather than confirmed consensus.",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 3. Negative Filter: Personal Opinions / Discussion
    has_opinion = any(re.search(pat, decision_text, re.IGNORECASE) for pat in DECISION_DISCUSSION_PATTERNS)
    has_explicit_decision = any(re.search(pat, decision_text, re.IGNORECASE) for pat in DECISION_EXPLICIT_PATTERNS)
    
    if has_opinion and not has_explicit_decision:
        return {
            "validation_status": STATUS_REJECTED_DISCUSSION,
            "validation_score": 0.30,
            "validation_reason": "Expresses an individual preference, opinion, or ongoing discussion without formal consensus.",
            "context_segment_ids": context_ids,
            "is_accepted": False
        }
        
    # 4. Positive Scoring
    if has_explicit_decision:
        return {
            "validation_status": STATUS_VERIFIED_DECISION,
            "validation_score": 0.95,
            "validation_reason": "Explicit resolution and consensus indicators detected in meeting transcript.",
            "context_segment_ids": context_ids,
            "is_accepted": True
        }
        
    # 5. Check context window for confirmation
    if context_segments:
        context_text = " ".join([s.get("clean_text", "") for s in context_segments])
        if re.search(r"\b(?:we agreed|all agreed|unanimous|approved|confirmed)\b", context_text, re.I):
            return {
                "validation_status": STATUS_LIKELY_DECISION,
                "validation_score": 0.75,
                "validation_reason": "Decision supported by surrounding conversational consensus.",
                "context_segment_ids": context_ids,
                "is_accepted": True
            }
            
    # Ambiguous
    return {
        "validation_status": STATUS_DECISION_NEEDS_REVIEW,
        "validation_score": 0.45,
        "validation_reason": "Ambiguous statement; requires human confirmation whether team consensus was reached.",
        "context_segment_ids": context_ids,
        "is_accepted": False
    }


def validate_all_extractions(
    extractions: Dict[str, Any],
    all_segments: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Validates all candidate Action Items and Decisions extracted from the transcript.
    Returns:
    - verified_actions (VERIFIED_ACTION and LIKELY_ACTION)
    - needs_review_actions
    - rejected_actions (with human-readable reasons)
    - verified_decisions (VERIFIED_DECISION and LIKELY_DECISION)
    - needs_review_decisions
    - rejected_decisions (with human-readable reasons)
    - validation_telemetry (quantitative counts & error taxonomy)
    """
    candidate_actions = extractions.get("action_items", [])
    candidate_decisions = extractions.get("decisions", [])
    
    verified_actions = []
    needs_review_actions = []
    rejected_actions = []
    
    action_error_counts = {
        "Conversational Action": 0,
        "Meta Commentary": 0,
        "Hypothetical Action": 0,
        "Question Phrased Action": 0,
        "Suggestion Phrased Action": 0,
        "Unclear Commitment": 0
    }
    
    for cand in candidate_actions:
        val_result = validate_action_item(cand, all_segments)
        item = dict(cand)
        item["validation_status"] = val_result["validation_status"]
        item["validation_score"] = val_result["validation_score"]
        item["validation_reason"] = val_result["validation_reason"]
        item["owner"] = val_result["owner"]
        item["deadline"] = val_result["deadline"]
        item["context_segment_ids"] = val_result["context_segment_ids"]
        
        status = val_result["validation_status"]
        if status in (STATUS_VERIFIED_ACTION, STATUS_LIKELY_ACTION):
            verified_actions.append(item)
        elif status == STATUS_NEEDS_REVIEW:
            needs_review_actions.append(item)
            action_error_counts["Unclear Commitment"] += 1
        else:
            rejected_actions.append(item)
            if status == STATUS_REJECTED_CONVERSATIONAL:
                action_error_counts["Conversational Action"] += 1
            elif status == STATUS_REJECTED_META_COMMENTARY:
                action_error_counts["Meta Commentary"] += 1
            elif status == STATUS_REJECTED_HYPOTHETICAL:
                action_error_counts["Hypothetical Action"] += 1
            elif status == STATUS_REJECTED_QUESTION:
                action_error_counts["Question Phrased Action"] += 1
            elif status == STATUS_REJECTED_SUGGESTION:
                action_error_counts["Suggestion Phrased Action"] += 1

    verified_decisions = []
    needs_review_decisions = []
    rejected_decisions = []
    
    decision_error_counts = {
        "Discussion/Opinion": 0,
        "Exploratory Suggestion": 0,
        "Question Phrased": 0,
        "Unconfirmed Consensus": 0
    }
    
    for cand in candidate_decisions:
        val_result = validate_decision(cand, all_segments)
        item = dict(cand)
        item["validation_status"] = val_result["validation_status"]
        item["validation_score"] = val_result["validation_score"]
        item["validation_reason"] = val_result["validation_reason"]
        item["context_segment_ids"] = val_result["context_segment_ids"]
        
        status = val_result["validation_status"]
        if status in (STATUS_VERIFIED_DECISION, STATUS_LIKELY_DECISION):
            verified_decisions.append(item)
        elif status == STATUS_DECISION_NEEDS_REVIEW:
            needs_review_decisions.append(item)
            decision_error_counts["Unconfirmed Consensus"] += 1
        else:
            rejected_decisions.append(item)
            if status == STATUS_REJECTED_DISCUSSION:
                decision_error_counts["Discussion/Opinion"] += 1
            elif status == STATUS_REJECTED_DECISION_SUGGESTION:
                decision_error_counts["Exploratory Suggestion"] += 1
            elif status == STATUS_REJECTED_DECISION_QUESTION:
                decision_error_counts["Question Phrased"] += 1

    telemetry = {
        "candidate_actions_count": len(candidate_actions),
        "verified_actions_count": len(verified_actions),
        "needs_review_actions_count": len(needs_review_actions),
        "rejected_actions_count": len(rejected_actions),
        "action_error_breakdown": action_error_counts,
        "candidate_decisions_count": len(candidate_decisions),
        "verified_decisions_count": len(verified_decisions),
        "needs_review_decisions_count": len(needs_review_decisions),
        "rejected_decisions_count": len(rejected_decisions),
        "decision_error_breakdown": decision_error_counts
    }
    
    return {
        "verified_actions": verified_actions,
        "needs_review_actions": needs_review_actions,
        "rejected_actions": rejected_actions,
        "verified_decisions": verified_decisions,
        "needs_review_decisions": needs_review_decisions,
        "rejected_decisions": rejected_decisions,
        "telemetry": telemetry
    }
