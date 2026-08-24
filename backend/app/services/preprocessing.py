import os
import re
from typing import List, Dict, Any, Optional

FILLER_WORDS_PATTERN = re.compile(
    r"\b(um+|uh+|er+|ah+|you know|like(?=\s+(?:we|I|they|it|you|this))|basically|sort of|kind of|I mean)\b",
    re.IGNORECASE
)

def clean_utterance_text(raw_text: str) -> str:
    """
    Cleans transcript text by removing spoken filler noise while strictly preserving semantic meaning.
    """
    # 1. Replace filler words
    cleaned = FILLER_WORDS_PATTERN.sub("", raw_text)
    
    # 2. Normalize multiple spaces, tabs, and dangling punctuation
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = re.sub(r"\s+([,.\?!;:])", r"\1", cleaned)
    cleaned = re.sub(r"([,.\?!;:])\1+", r"\1", cleaned)
    
    # 3. Trim
    cleaned = cleaned.strip()
    return cleaned if cleaned else raw_text.strip()

def sanitize_meeting_title(raw_title: str = None, filename: str = None) -> str:
    """
    Sanitizes user-provided or filename-derived meeting titles:
    - Strips audio bitrates e.g. (128k), [128k], 128kbps, (320k), [320k]
    - Strips video tags e.g. (720p), (1080p), [1080p], [4k]
    - Strips media noise e.g. (Official Audio), (Official Video), [Lyrics]
    - Strips channel suffixes e.g. ' - Business English Channel' or ' - YouTube'
    - Normalizes underscores and multiple spaces
    - Preserves cleanly capitalized custom titles
    """
    text = (raw_title or "").strip()
    if not text and filename:
        text = os.path.splitext(os.path.basename(filename))[0]
        
    if not text:
        return "Meeting Session"
        
    # Remove bitrate and quality tags
    text = re.sub(r'[\(\[]\s*\d{2,4}[kK](?:bps)?\s*[\)\]]', '', text)
    text = re.sub(r'[\(\[]\s*\d{3,4}[pP]\s*[\)\]]', '', text)
    text = re.sub(r'[\(\[]\s*(?:official\s+audio|official\s+video|lyrics|hd|4k|1080p|720p)\s*[\)\]]', '', text, flags=re.I)
    
    # Remove channel suffixes like " - Business English Channel"
    text = re.sub(r'\s*-\s*(?:[A-Za-z0-9\s]+(?:Channel|Podcast|Episode|Official|Media|Recordings|Record))\s*$', '', text, flags=re.I)
    
    # Replace underscores/dashes with spaces
    text = text.replace('_', ' ')
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Clean leading/trailing punctuation
    text = text.strip(" -–—:;,.")
    
    if not text:
        return "Meeting Session"
        
    # If the user-provided title has reasonable mixed casing, preserve it, else title-case
    if text.isupper() or text.islower() or (sum(1 for c in text if c.isupper()) <= 1 and len(text) > 10):
        text = text.title()
        
    return text

def preprocess_segments(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Applies non-destructive cleaning to every segment.
    """
    processed = []
    for seg in segments:
        clean_text = clean_utterance_text(seg["original_text"])
        seg_copy = dict(seg)
        seg_copy["clean_text"] = clean_text
        processed.append(seg_copy)
    return processed

