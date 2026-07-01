
import re
from difflib import SequenceMatcher
from collections import Counter

from pygments.lexers import (
    CLexer, CppLexer,
    JavascriptLexer, JavaLexer,
    PythonLexer
)
from pygments.token import Token

SUPPORTED_EXTENSIONS = {
    ".py":   "python",
    ".java": "java",
    ".c":    "c",
    ".cpp":  "cpp",
    ".cc":   "cpp",
    ".cxx":  "cpp",
    ".js":   "javascript",
    ".jsx":  "javascript",
}

LANGUAGE_LEXERS = {
    "python":     PythonLexer(),
    "java":       JavaLexer(),
    "c":          CLexer(),
    "cpp":        CppLexer(),
    "javascript": JavascriptLexer(),
}

# Control flow keywords per language — used for profile similarity
CONTROL_KEYWORDS = {
    "c":          {"if", "else", "for", "while", "do", "switch", "case", "return", "break", "continue"},
    "cpp":        {"if", "else", "for", "while", "do", "switch", "case", "return", "break", "continue", "try", "catch"},
    "javascript": {"if", "else", "for", "while", "do", "switch", "case", "return", "break", "continue", "try", "catch", "function"},
    "java":       {"if", "else", "for", "while", "do", "switch", "case", "return", "break", "continue", "try", "catch"},
    "python":     {"if", "else", "elif", "for", "while", "return", "break", "continue", "try", "except", "def", "class"},
}


def detect_language(filename: str) -> str:
   
    if not filename:
        return "unknown"
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return SUPPORTED_EXTENSIONS.get(ext, "unknown")


def is_supported(filename: str) -> bool:
    return detect_language(filename) != "unknown"


def normalize_tokens(code: str, language: str) -> list:
   
    lexer = LANGUAGE_LEXERS.get(language)
    if not lexer:
        
        return [t for t in code.split() if t]

    tokens = list(lexer.get_tokens(code))
    normalized = []

    for ttype, val in tokens:
        val_stripped = val.strip()
        if not val_stripped:
            continue

        ttype_str = str(ttype)

        # Remove all comments
        if ttype in Token.Comment or ttype_str.startswith("Token.Comment"):
            continue

     
        if ttype in Token.Name or ttype_str.startswith("Token.Name"):
            normalized.append("VAR")

        elif ttype_str.startswith("Token.Literal.String"):
            normalized.append("STR")

        elif ttype_str.startswith("Token.Literal.Number") or ttype_str.startswith("Token.Literal.Integer"):
            normalized.append("NUM")

        else:
            normalized.append(val_stripped)

    return normalized

def token_sequence_similarity(tokens1: list, tokens2: list) -> float:
   
    if not tokens1 or not tokens2:
        return 0.0
    return SequenceMatcher(None, tokens1, tokens2).ratio() * 100


def token_bag_similarity(tokens1: list, tokens2: list) -> float:
   
    if not tokens1 or not tokens2:
        return 0.0

    bag1 = Counter(tokens1)
    bag2 = Counter(tokens2)

    intersection = sum((bag1 & bag2).values())
    smaller = min(sum(bag1.values()), sum(bag2.values()))

    return (intersection / smaller) * 100 if smaller > 0 else 0.0

def control_flow_similarity(tokens1: list, tokens2: list, language: str) -> float:
    
    keywords = CONTROL_KEYWORDS.get(language, set())
    if not keywords:
        return 100.0

    def get_profile(tokens):
        return Counter(t for t in tokens if t in keywords)

    p1 = get_profile(tokens1)
    p2 = get_profile(tokens2)

    all_keys = set(p1.keys()) | set(p2.keys())
    if not all_keys:
        return 100.0  

    diff = sum(abs(p1.get(k, 0) - p2.get(k, 0)) for k in all_keys)
    total = sum(max(p1.get(k, 0), p2.get(k, 0)) for k in all_keys)

    return (1 - diff / total) * 100 if total > 0 else 100.0

def language_similarity(code1: str, code2: str, language: str) -> float:
   
    try:
        tokens1 = normalize_tokens(code1, language)
        tokens2 = normalize_tokens(code2, language)

        if not tokens1 or not tokens2:
            return 0.0

        l1 = token_sequence_similarity(tokens1, tokens2)
        l2 = token_bag_similarity(tokens1, tokens2)
        l3 = control_flow_similarity(tokens1, tokens2, language)

        score = (l1 * 0.40) + (l2 * 0.30) + (l3 * 0.30)
        return round(score, 2)

    except Exception:
        return 0.0

def language_similarity_detailed(code1: str, code2: str, language: str) -> dict:

    try:
        tokens1 = normalize_tokens(code1, language)
        tokens2 = normalize_tokens(code2, language)

        l1 = token_sequence_similarity(tokens1, tokens2)
        l2 = token_bag_similarity(tokens1, tokens2)
        l3 = control_flow_similarity(tokens1, tokens2, language)

        final = round((l1 * 0.40) + (l2 * 0.30) + (l3 * 0.30), 2)

        # Smart flags
        flags = []
        raw_text = SequenceMatcher(None, code1, code2).ratio() * 100
        if l1 > 85 and raw_text < 60:
            flags.append("Variable/function renaming detected")
        if l3 > 90:
            flags.append("Identical control flow structure")
        if l2 > 90 and raw_text < 50:
            flags.append("Statement reordering detected")
        if l1 > 90:
            flags.append("Matching code blocks found (copy-paste suspected)")
        if not flags and final > 70:
            flags.append("General structural similarity")

        if final >= 80:
            verdict = "High — likely plagiarised"
        elif final >= 50:
            verdict = "Moderate — manual review recommended"
        else:
            verdict = "Low — likely original"

        return {
            "language":          language.upper(),
            "token_sequence":    round(l1, 2),
            "token_bag":         round(l2, 2),
            "control_flow":      round(l3, 2),
            "final_score":       final,
            "verdict":           verdict,
            "flags":             flags
        }

    except Exception as e:
        return {
            "language": language.upper(),
            "token_sequence": 0, "token_bag": 0, "control_flow": 0,
            "final_score": 0,
            "verdict": "Error during analysis",
            "flags": [str(e)]
        }