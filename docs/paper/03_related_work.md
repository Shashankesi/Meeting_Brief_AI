# Section 2: Related Work & Technical Foundations

## 2.1 Automatic Speech Recognition (ASR)
Automatic speech recognition has advanced from hybrid HMM-DNN models to end-to-end transformer architectures. Foundations like OpenAI Whisper (Radford et al., 2023) achieve robust zero-shot transcription across diverse acoustic environments by training on 680,000 hours of weakly supervised audio. While high transcription accuracy is a necessary precursor for conversational intelligence, raw transcript text remains unstructured and verbose, requiring specialized semantic post-processing.

## 2.2 Meeting Summarization
Early meeting summarization research focused on extractive sentence selection from conversational corpora such as the AMI Meeting Corpus (Carletta et al., 2005) and the ICSI Meeting Corpus (Janin et al., 2003). Recent benchmarks, including QMSum (Zhong et al., 2021) and MeetingBank (Hu et al., 2023), evaluate abstractive neural summarization models. However, abstractive summarizers applied directly to multi-speaker transcripts frequently suffer from factual hallucinations and omission of critical operational constraints (Kryscinski et al., 2020).

## 2.3 Decision and Action Extraction
Automated extraction of action items and decisions was pioneered through sequence tagging and lexical pattern matching (Purver et al., 2007; Fernau et al., 2012). While effective on isolated sentences, these methods treat conversational utterances independently, lacking mechanisms to track chronological deadline revisions or resolve contested proposals across extended dialogue turns.

## 2.4 Speaker-Aware Meeting Understanding
Dialogue acts and conversational commitments are inherently tied to participant identities. Failing to explicitly model speaker turns leads to owner misattributions, where passive discussion participants are incorrectly assigned task ownership. Speaker turn segmentation provides the structural foundation for associating verbal commitments with specific individuals.

## 2.5 Evidence-Grounded Generation
To mitigate hallucinations in language model outputs, retrieval-augmented generation (RAG) frameworks (Lewis et al., 2020) and fact-verification datasets (Thorne et al., 2018; Kryscinski et al., 2020) emphasize grounding generated text in source evidence. In conversational settings, grounding requires mapping extracted assertions to specific timestamped dialogue turns rather than flat document chunks.

## 2.6 Temporal Reasoning & Event Ordering
Conversational negotiations progress through distinct temporal phases. Foundational specifications such as TimeML (Pustejovsky et al., 2003) formalize event ordering and temporal relations. In meeting contexts, temporal reasoning must model how provisional proposals evolve into finalized agreements through iterative discussion.

## 2.7 Conflict Detection
Organizational meetings frequently involve conflicting priorities, overlapping deadline estimates, and disputed task ownership. Traditional summarization systems tend to smooth over disagreements or arbitrarily select one viewpoint. Detecting and preserving explicit conflict states is vital for organizational transparency.

## 2.8 Research Gap
Existing literature exhibits a clear gap: while speech recognition (Radford et al., 2023), extractive action detection (Purver et al., 2007), and RAG grounding (Lewis et al., 2020) exist as separate techniques, standard systems lack an integrated architecture that combines **speaker-attributed 11-class extraction**, **bidirectional claim-evidence grounding**, **finite state machine temporal evolution**, and **conflict detection** into an auditable executive brief.

## 2.9 Positioning of the Proposed System
Our proposed system bridges this gap by introducing an intermediate **Claim–Evidence–Temporal Verification Graph**. Operating entirely locally on CPU, the architecture validates extracted claims against verbatim transcript turns before brief generation, providing full auditability and eliminating unsupported assertions.
