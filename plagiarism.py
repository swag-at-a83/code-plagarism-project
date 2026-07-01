from difflib import SequenceMatcher
from ast_detector import ast_similarity, get_detailed_breakdown
from language_detector import (
    detect_language,
    language_similarity,
    language_similarity_detailed
)


def normalize_code(code: str) -> str:
    """
    Removes formatting noise:
    - Blank lines
    - Trailing whitespace per line

    CRITICAL: uses rstrip() NOT strip()
    strip() removes indentation -> breaks Python
    syntax -> ast.parse() fails -> 30% score bug
    """
    lines = code.strip().splitlines()
    cleaned = [line.rstrip() for line in lines if line.strip()]
    return "\n".join(cleaned)


def text_similarity(code1: str, code2: str) -> float:
    """Surface-level text similarity using SequenceMatcher."""
    matcher = SequenceMatcher(None, code1, code2)
    return matcher.ratio() * 100


# ─────────────────────────────────────────────
#  ROUTER — picks detector based on language
# ─────────────────────────────────────────────

def calculate_similarity(code1: str, code2: str, filename1: str = "", filename2: str = ""):
    """
    Main similarity function. Routes to correct detector.

    Returns:
        similarity (float)  -- final score 0-100
        level (str)         -- High / Moderate / Low similarity
        norm1 (str)         -- normalized code 1
        norm2 (str)         -- normalized code 2
    """
    norm1 = normalize_code(code1)
    norm2 = normalize_code(code2)

    if len(code1) > 100000 or len(code2) > 100000:
        return 0, "File too large", "", ""

    lang1 = detect_language(filename1)
    lang2 = detect_language(filename2)
    language = lang1 if lang1 != "unknown" else lang2

    text_sim = text_similarity(norm1, norm2)

    if language in ("python", "unknown"):
        ast_sim = ast_similarity(norm1, norm2)
        similarity = round((text_sim * 0.30) + (ast_sim * 0.70), 2)
    elif language == "java":
        lang_sim = language_similarity(norm1, norm2, "java")
        similarity = round((text_sim * 0.30) + (lang_sim * 0.70), 2)
    elif language in ("c", "cpp"):
        lang_sim = language_similarity(norm1, norm2, language)
        similarity = round((text_sim * 0.30) + (lang_sim * 0.70), 2)
    elif language == "javascript":
        lang_sim = language_similarity(norm1, norm2, "javascript")
        similarity = round((text_sim * 0.30) + (lang_sim * 0.70), 2)
    else:
        similarity = round(text_sim, 2)

    if similarity >= 80:
        level = "High similarity"
    elif similarity >= 50:
        level = "Moderate similarity"
    else:
        level = "Low similarity"

    return similarity, level, norm1, norm2


def calculate_similarity_detailed(code1: str, code2: str, filename1: str = "", filename2: str = ""):
    """
    Extended version returning per-layer breakdown.

    Returns:
        similarity (float)
        level (str)
        norm1 (str)
        norm2 (str)
        breakdown (dict)
    """
    norm1 = normalize_code(code1)
    norm2 = normalize_code(code2)

    if len(code1) > 100000 or len(code2) > 100000:
        empty = {"language": "unknown", "final_score": 0, "verdict": "File too large", "flags": []}
        return 0, "File too large", "", "", empty

    lang1 = detect_language(filename1)
    lang2 = detect_language(filename2)
    language = lang1 if lang1 != "unknown" else lang2

    text_sim = text_similarity(norm1, norm2)

    if language in ("python", "unknown"):
        breakdown = get_detailed_breakdown(norm1, norm2)
        breakdown["language"] = "PYTHON"
        ast_sim = breakdown["final_score"]
        similarity = round((text_sim * 0.30) + (ast_sim * 0.70), 2)
    else:
        lang_label = language if language != "unknown" else "java"
        breakdown = language_similarity_detailed(norm1, norm2, lang_label)
        lang_sim = breakdown["final_score"]
        similarity = round((text_sim * 0.30) + (lang_sim * 0.70), 2)

    breakdown["text_similarity"] = round(text_sim, 2)
    breakdown["hybrid_score"] = similarity

    if similarity >= 80:
        level = "High similarity"
    elif similarity >= 50:
        level = "Moderate similarity"
    else:
        level = "Low similarity"

    return similarity, level, norm1, norm2, breakdown
