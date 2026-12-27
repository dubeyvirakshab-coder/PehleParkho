
import re
from datetime import datetime


# Words and patterns that may indicate factual claims.
FACTUAL_INDICATORS = [
    "is", "are", "was", "were",
    "has", "have", "had",
    "caused", "announced", "reported",
    "confirmed", "increased", "decreased",
    "won", "killed", "injured",
    "discovered", "launched", "banned",
    "according to"
]

OPINION_INDICATORS = [
    "i think", "i believe", "in my opinion",
    "i feel", "beautiful", "terrible",
    "best", "worst"
]


def normalize_text(text: str) -> str:
    """Clean submitted text."""

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = text.strip()
    text = re.sub(r"\s+", " ", text)

    return text


def split_into_sentences(text: str) -> list:
    """Split text into individual sentences."""

    if not text:
        return []

    sentences = re.split(
        r'(?<=[.!?])\s+(?=[A-Z0-9"\'])',
        text
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def extract_dates(text: str) -> list:
    """Identify common date formats."""

    pattern = (
        r'\b(?:'
        r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}'
        r'|'
        r'\d{4}-\d{2}-\d{2}'
        r'|'
        r'(?:January|February|March|April|May|June|July|'
        r'August|September|October|November|December)'
        r'\s+\d{1,2},?\s+\d{4}'
        r')\b'
    )

    return re.findall(pattern, text, flags=re.IGNORECASE)


def extract_numbers(text: str) -> list:
    """Identify numerical information."""

    return re.findall(
        r'\b\d+(?:,\d{3})*(?:\.\d+)?%?\b',
        text
    )


def identify_claim_type(sentence: str) -> str:
    """Classify a sentence as a possible factual claim or opinion."""

    lower_sentence = sentence.lower()

    if any(word in lower_sentence for word in OPINION_INDICATORS):
        return "Opinion / subjective statement"

    if (
        any(word in lower_sentence for word in FACTUAL_INDICATORS)
        or re.search(r'\d', sentence)
    ):
        return "Potential factual claim"

    return "Needs further analysis"


def analyze_text(submitted_text: str) -> dict:
    """
    Analyze submitted text and prepare claim candidates.

    This module does not verify factual accuracy.
    Evidence retrieval and verification will be separate stages.
    """

    text = normalize_text(submitted_text)

    if not text:
        return {
            "success": False,
            "message": "No text was provided.",
            "claims": []
        }

    sentences = split_into_sentences(text)

    claims = []

    for index, sentence in enumerate(sentences, start=1):

        claims.append({
            "claim_id": index,
            "statement": sentence,
            "type": identify_claim_type(sentence),
            "dates": extract_dates(sentence),
            "numbers": extract_numbers(sentence)
        })

    return {
        "success": True,
        "analyzed_at": datetime.now().astimezone().isoformat(),
        "original_text": text,
        "total_sentences": len(sentences),
        "claims": claims,
        "verification_status": "AWAITING_EVIDENCE",
        "message": (
            "Potential claims extracted. "
            "Factual verification has not yet been performed."
        )
    }
