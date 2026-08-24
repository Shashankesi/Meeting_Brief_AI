"""
Prompt Registry for Meeting Brief AI Research Benchmark
Provides immutable, versioned prompts for controlled experiments (A0 through A4b).
"""

from typing import Dict, Any

PROMPT_VERSIONS: Dict[str, Dict[str, Any]] = {
    "A0_direct_llm": {
        "prompt_id": "A0_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A0_direct_llm",
        "description": "Baseline unsegmented direct LLM meeting summarization prompt without citation or verification constraints.",
        "template": (
            "You are an assistant that summarizes meetings. Summarize the following transcript. "
            "Extract all main decisions and action items you find.\n\n"
            "TRANSCRIPT:\n{transcript_text}\n\n"
            "Format your response with 'Decisions' and 'Action Items' sections."
        )
    },
    "A1_preprocessing": {
        "prompt_id": "A1_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A1_preprocessing",
        "description": "Preprocessed and normalized transcript without speaker attribution.",
        "template": (
            "You are an expert meeting analyst. The following is a normalized and cleaned meeting transcript. "
            "Extract key decisions and commitments.\n\n"
            "CLEANED TRANSCRIPT:\n{transcript_text}\n\n"
            "Provide structured Decisions and Action Items."
        )
    },
    "A2_speaker_aware": {
        "prompt_id": "A2_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A2_speaker_aware",
        "description": "Speaker-attributed turn segments with diarization tags.",
        "template": (
            "You are an expert meeting analyst. The transcript below includes diarized speaker turns. "
            "Carefully attribute every decision and action item to the speaker who stated or agreed to it. "
            "If an owner is not explicitly stated, mark owner as 'Not specified'.\n\n"
            "DIARIZED TRANSCRIPT:\n{transcript_text}"
        )
    },
    "A3_evidence_grounding": {
        "prompt_id": "A3_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A3_evidence_grounding",
        "description": "Citation-bound evidence retrieval with segment anchor mapping.",
        "template": (
            "You are an evidence-grounded research assistant. For every extracted decision, action item, "
            "or risk, provide direct lexical quotes and segment timestamp references from the transcript. "
            "Never assert facts without transcript evidence quotes.\n\n"
            "SEGMENTED TRANSCRIPT:\n{transcript_text}"
        )
    },
    "A4_full_pipeline": {
        "prompt_id": "A4_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A4_full_pipeline",
        "description": "Complete Claim-Evidence-Temporal Verification Graph guided synthesis.",
        "template": (
            "You are the Claim-Evidence-Temporal Verification Brief Generator. "
            "Synthesize the verified relational claims, decision evolution lineages, and resolved conflict states. "
            "Flag any unverified or conflicting assertions explicitly as UNRESOLVED.\n\n"
            "VERIFIED RELATIONAL GRAPH:\n{transcript_text}"
        )
    },
    "A4a_without_temporal": {
        "prompt_id": "A4A_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A4a_without_temporal",
        "description": "Evidence-grounded pipeline with static claim verification, omitting temporal evolution and conflict state tracking.",
        "template": (
            "You are a citation-verified meeting summarizer. Extract grounded claims and verify evidence sufficiency "
            "without temporal multi-turn evolution modeling.\n\n"
            "TRANSCRIPT:\n{transcript_text}"
        )
    },
    "A4b_with_temporal": {
        "prompt_id": "A4B_PROMPT_V1",
        "prompt_version": "v1.0.0",
        "pipeline": "A4b_with_temporal",
        "description": "Full proposed pipeline with multi-turn decision evolution FSM and temporal conflict resolution.",
        "template": (
            "You are the Claim-Evidence-Temporal Verification Brief Generator with dynamic turn evolution tracking. "
            "Track decision lifecycles (Proposal -> Objection -> Modification -> Consensus) and task amendment histories.\n\n"
            "RELATIONAL & TEMPORAL GRAPH:\n{transcript_text}"
        )
    }
}

def get_prompt_for_pipeline(pipeline_id: str) -> Dict[str, Any]:
    pid = pipeline_id.lower().replace("-", "_")
    for key, val in PROMPT_VERSIONS.items():
        if key.lower() == pid or pid in key.lower():
            return val
    return PROMPT_VERSIONS["A4_full_pipeline"]
