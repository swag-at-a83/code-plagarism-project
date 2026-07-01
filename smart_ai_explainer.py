import re
from collections import Counter

def normalize_code(code):
    # Remove comments
    code = re.sub(r"#.*", "", code)
    code = re.sub(r"//.*", "", code)

    # Remove strings
    code = re.sub(r"\".*?\"", "", code)
    code = re.sub(r"\'.*?\'", "", code)

    # Replace variable names
    code = re.sub(r"\b[a-zA-Z_][a-zA-Z0-9_]*\b", "VAR", code)

    # Remove extra spaces
    return re.sub(r"\s+", " ", code).strip()


def structure_similarity(c1, c2):
    n1 = normalize_code(c1)
    n2 = normalize_code(c2)

    tokens1 = n1.split()
    tokens2 = n2.split()

    common = Counter(tokens1) & Counter(tokens2)
    overlap = sum(common.values())

    return overlap / max(len(tokens1), 1)


def generate_smart_explanation(c1, c2, similarity):
    structural = structure_similarity(c1, c2)

    explanations = []

    # Structure analysis
    if structural > 0.7:
        explanations.append("The overall code structure is highly similar, indicating strong logical overlap.")
    elif structural > 0.4:
        explanations.append("Several logical blocks and control structures appear similar.")
    else:
        explanations.append("The overall code structure appears largely different.")

    # Similarity level analysis
    if similarity > 85:
        explanations.append("The similarity percentage is extremely high, suggesting direct copying with minimal modification.")
    elif similarity > 65:
        explanations.append("High similarity indicates potential plagiarism with minor attempts at obfuscation such as renaming variables.")
    elif similarity > 40:
        explanations.append("Moderate similarity may be due to shared algorithmic approach rather than direct copying.")
    else:
        explanations.append("Low similarity suggests independently written implementations.")

    # Heuristic detection
    if similarity > 70 and structural > 0.6:
        explanations.append("This combination strongly suggests intentional plagiarism rather than coincidence.")

    return " ".join(explanations)
