import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-haiku-4-5-20251001"


# ─────────────────────────────────────────────
#  HELPER — Call Claude API
# ─────────────────────────────────────────────

def _call_claude(prompt: str, max_tokens: int = 1000) -> str:
    """
    Sends a prompt to Claude API and returns the text response.
    Reads ANTHROPIC_API_KEY from your .env file.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY", "")

    if not api_key:
        return "API error: ANTHROPIC_API_KEY not found in .env file"

    headers = {
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
        "x-api-key": api_key          # ✅ FIX: API key was missing from headers
    }

    payload = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(ANTHROPIC_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data["content"][0]["text"].strip()

    except requests.exceptions.HTTPError as e:
        # Show the actual API error message from Anthropic
        try:
            error_detail = response.json().get("error", {}).get("message", str(e))
        except Exception:
            error_detail = str(e)
        return f"API error: {error_detail}"

    except requests.exceptions.RequestException as e:
        return f"API error: {str(e)}"
    except (KeyError, IndexError):
        return "Unexpected API response format."


# ─────────────────────────────────────────────
#  MAIN — get_ai_suspicion_score()
# ─────────────────────────────────────────────

def get_ai_suspicion_score(
    code1: str,
    code2: str,
    similarity_score: float,
    breakdown: dict = None
) -> dict:
    """
    Uses Claude API to deeply analyze two code files and return:
    - suspicion_score (0–100)
    - confidence (Low / Medium / High)
    - techniques_detected (list of cheating methods found)
    - explanation (human-readable paragraph for teacher)
    - recommendation (what teacher should do)

    Parameters:
        code1            — first student's code
        code2            — second student's code
        similarity_score — hybrid score from plagiarism.py
        breakdown        — optional dict from get_detailed_breakdown()
    """

    # Build breakdown context if available
    breakdown_context = ""
    if breakdown:
        breakdown_context = f"""
AST Analysis Breakdown:
- Normalized AST similarity:    {breakdown.get('normalized_ast', 'N/A')}%
- Node sequence similarity:     {breakdown.get('node_sequence', 'N/A')}%
- Subtree fingerprint match:    {breakdown.get('subtree_fingerprint', 'N/A')}%
- Control flow similarity:      {breakdown.get('control_flow', 'N/A')}%
- Token bag similarity:         {breakdown.get('token_bag', 'N/A')}%
- Detected flags:               {', '.join(breakdown.get('flags', [])) or 'None'}
"""

    prompt = f"""You are an expert academic integrity analyst and computer science professor.
You are analyzing two student code submissions for plagiarism.

The automated detection system has given a similarity score of {similarity_score:.1f}%.
{breakdown_context}

--- STUDENT A CODE ---
{code1[:3000]}

--- STUDENT B CODE ---
{code2[:3000]}

Perform a deep expert analysis. Look for:
1. Renamed variables, functions, or arguments
2. Reordered statements or functions
3. Added/removed comments or print statements (dead code)
4. Swapped loop types (for ↔ while)
5. Restructured logic that produces the same result
6. Copied helper functions with minor edits
7. Identical algorithm implementation despite surface differences

Respond ONLY with a valid JSON object in exactly this format (no extra text, no markdown):
{{
  "suspicion_score": <integer 0-100>,
  "confidence": "<Low|Medium|High>",
  "techniques_detected": ["<technique1>", "<technique2>"],
  "explanation": "<2-3 sentence human-readable explanation for a teacher>",
  "recommendation": "<one clear action the teacher should take>",
  "most_suspicious_section": "<short code snippet or description of the most suspicious part>"
}}"""

    raw_response = _call_claude(prompt, max_tokens=1000)

    # ── Parse JSON safely ──
    try:
        # Strip markdown fences if Claude adds them
        clean = raw_response.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        clean = clean.strip()

        result = json.loads(clean)

        # Validate and sanitize fields
        result["suspicion_score"] = max(0, min(100, int(result.get("suspicion_score", 0))))
        result["confidence"] = result.get("confidence", "Medium")
        result["techniques_detected"] = result.get("techniques_detected", [])
        result["explanation"] = result.get("explanation", "No explanation available.")
        result["recommendation"] = result.get("recommendation", "Manual review recommended.")
        result["most_suspicious_section"] = result.get("most_suspicious_section", "N/A")

        return result

    except (json.JSONDecodeError, ValueError):
        # Fallback if Claude returns non-JSON
        return {
            "suspicion_score": int(similarity_score),
            "confidence": "Medium",
            "techniques_detected": ["Unable to parse AI response"],
            "explanation": raw_response[:300] if raw_response else "Analysis failed.",
            "recommendation": "Manual review recommended.",
            "most_suspicious_section": "N/A"
        }


# ─────────────────────────────────────────────
#  BONUS — get_ai_feedback_for_student()
#  Generates a warning message for the student
#  (shown after teacher reviews and confirms)
# ─────────────────────────────────────────────

def get_ai_feedback_for_student(
    suspicion_score: float,
    techniques: list,
    student_name: str = "Student"
) -> str:
    """
    Generates a professional, educational warning message
    to show or send to the flagged student.
    """
    techniques_str = ", ".join(techniques) if techniques else "structural similarity"

    prompt = f"""You are an academic integrity officer writing a formal but
educational warning message to a student named {student_name}.

The plagiarism detection system flagged their submission with:
- Suspicion score: {suspicion_score}/100
- Detected techniques: {techniques_str}

Write a SHORT (3-4 sentence) professional message that:
1. Informs them their submission was flagged
2. Briefly explains what was detected (without being accusatory)
3. Asks them to meet with their instructor
4. Reminds them of academic integrity importance

Write only the message text, no subject line, no JSON."""

    return _call_claude(prompt, max_tokens=300)


# ─────────────────────────────────────────────
#  BONUS — batch_ai_risk_summary()
#  For Teacher Dashboard: summarize ALL pairs
#  in one AI call instead of N separate calls
# ─────────────────────────────────────────────

def batch_ai_risk_summary(pairs: list) -> str:
    """
    Takes a list of high-risk pairs and generates a
    class-level summary report for the teacher.

    pairs = [
        {"file1": "a.py", "file2": "b.py", "score": 91.2},
        {"file1": "c.py", "file2": "d.py", "score": 85.4},
    ]

    Returns a human-readable summary paragraph.
    """
    if not pairs:
        return "No high-risk pairs detected in this batch."

    pairs_text = "\n".join(
        f"- {p['file1']} vs {p['file2']}: {p['score']:.1f}% similarity"
        for p in pairs
    )

    prompt = f"""You are an academic integrity analyst reviewing a batch of
student code submissions.

The following pairs were flagged as high similarity:
{pairs_text}

Write a brief (4-5 sentence) professional summary for the teacher that:
1. States how many pairs were flagged
2. Identifies any patterns (e.g. one student appears in multiple pairs)
3. Gives an overall risk assessment
4. Recommends next steps

Write only the summary paragraph, no JSON, no bullet points."""

    return _call_claude(prompt, max_tokens=400)
