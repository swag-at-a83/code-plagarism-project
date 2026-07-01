import ast
import copy
import hashlib
from difflib import SequenceMatcher
from collections import Counter


def _get_normalized_tree(code: str):
    tree = ast.parse(code)
    tree_copy = copy.deepcopy(tree)   # fresh copy every time
    return DeepNormalizer().visit(tree_copy)  # brand new instance every time

# Now both calls are completely independent:
    norm_tree1 = _get_normalized_tree(code1)  # clean instance
    norm_tree2 = _get_normalized_tree(code2)  # clean instance
# Same input → same output → 100% ✅


# ─────────────────────────────────────────────
#  LAYER 1 — Deep AST Normalizer
#  Strips ALL identifiers so only structure remains
# ─────────────────────────────────────────────

class DeepNormalizer(ast.NodeTransformer):
    """
    Transforms AST to a canonical form:
    - All variable names → 'var'
    - All function names → 'func'
    - All argument names → 'arg'
    - All class names   → 'cls'
    - All string literals → 'str'
    - All number literals → 0
    - All attribute names → 'attr'
    - Loop types normalized (for/while share same subtree walk)
    """

    def visit_Name(self, node):
        node.id = "var"
        return self.generic_visit(node)

    def visit_arg(self, node):
        node.arg = "arg"
        return self.generic_visit(node)

    def visit_FunctionDef(self, node):
        node.name = "func"
        return self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        node.name = "func"
        return self.generic_visit(node)

    def visit_ClassDef(self, node):
        node.name = "cls"
        return self.generic_visit(node)

    def visit_Constant(self, node):
        # Normalize all literals
        if isinstance(node.value, str):
            node.value = "str"
        elif isinstance(node.value, (int, float, complex)):
            node.value = 0
        elif isinstance(node.value, bool):
            node.value = False
        return self.generic_visit(node)

    def visit_Attribute(self, node):
        node.attr = "attr"
        return self.generic_visit(node)

    def visit_Import(self, node):
        # Normalize import names
        for alias in node.names:
            alias.name = "module"
            alias.asname = None
        return self.generic_visit(node)

    def visit_ImportFrom(self, node):
        node.module = "module"
        for alias in node.names:
            alias.name = "module"
            alias.asname = None
        return self.generic_visit(node)

    def visit_Global(self, node):
        node.names = ["var"] * len(node.names)
        return self.generic_visit(node)

    def visit_Nonlocal(self, node):
        node.names = ["var"] * len(node.names)
        return self.generic_visit(node)


# ─────────────────────────────────────────────
#  LAYER 2 — Structural Node Sequence
#  Extracts ordered node type sequence for comparison
# ─────────────────────────────────────────────

def get_node_sequence(tree):
    """
    Returns a list of AST node type names in walk order.
    Used for sequence-level similarity.
    Example: ['Module','FunctionDef','For','BinOp','Return']
    """
    return [type(node).__name__ for node in ast.walk(tree)]


# ─────────────────────────────────────────────
#  LAYER 3 — Subtree Fingerprinting (Winnowing-style)
#  Hashes every subtree independently.
#  Catches copy-pasted blocks even if surrounding code differs.
# ─────────────────────────────────────────────

def hash_subtree(node):
    """SHA256 hash of a normalized subtree dump."""
    try:
        dumped = ast.dump(node)
        return hashlib.sha256(dumped.encode()).hexdigest()[:16]
    except Exception:
        return None


def get_subtree_hashes(tree, min_depth=2):
    """
    Returns a Counter of hashes for all subtrees with depth >= min_depth.
    Larger subtrees = more meaningful structural units.
    """
    hashes = []

    for node in ast.walk(tree):
        # Only hash meaningful structural nodes
        if isinstance(node, (
            ast.FunctionDef, ast.AsyncFunctionDef,
            ast.ClassDef, ast.For, ast.While,
            ast.If, ast.With, ast.Try,
            ast.ListComp, ast.DictComp, ast.SetComp,
            ast.BinOp, ast.BoolOp, ast.Compare,
            ast.Return, ast.Assign, ast.AugAssign,
            ast.Call, ast.Lambda
        )):
            h = hash_subtree(node)
            if h:
                hashes.append(h)

    return Counter(hashes)


def fingerprint_similarity(hashes1, hashes2):
    """
    Weighted Jaccard similarity between two subtree fingerprint Counters.

    Formula: shared / (total1 + total2 - shared)
    When files are identical: shared = total1 = total2
    → shared / (total + total - total) = total/total = 1.0 = 100% ✅

    BUG FIX 2: Previous formula subtracted shared only once,
    giving ~50% for identical files instead of 100%.
    """
    if not hashes1 or not hashes2:
        return 0.0

    intersection = set(hashes1.keys()) & set(hashes2.keys())

    shared = sum(min(hashes1[h], hashes2[h]) for h in intersection)
    total1 = sum(hashes1.values())
    total2 = sum(hashes2.values())

    # Correct Jaccard denominator: union = A + B - intersection
    denominator = total1 + total2 - shared

    return (shared / denominator) * 100 if denominator > 0 else 0.0


# ─────────────────────────────────────────────
#  LAYER 4 — Control Flow Profile
#  Counts loop/branch types — catches restructuring
# ─────────────────────────────────────────────

def get_control_flow_profile(tree):
    """
    Returns a normalized profile of control flow nodes.
    A student who converts 'for' to 'while' will still
    have the same total loop count.
    """
    profile = {
        "loops": 0,       # for + while combined
        "branches": 0,    # if/elif/else
        "try_except": 0,
        "functions": 0,
        "classes": 0,
        "returns": 0,
        "comprehensions": 0,
        "lambdas": 0,
    }

    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)):
            profile["loops"] += 1
        elif isinstance(node, ast.If):
            profile["branches"] += 1
        elif isinstance(node, ast.Try):
            profile["try_except"] += 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            profile["functions"] += 1
        elif isinstance(node, ast.ClassDef):
            profile["classes"] += 1
        elif isinstance(node, ast.Return):
            profile["returns"] += 1
        elif isinstance(node, (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
            profile["comprehensions"] += 1
        elif isinstance(node, ast.Lambda):
            profile["lambdas"] += 1

    return profile


def profile_similarity(p1, p2):
    """
    Cosine-style similarity between two control flow profiles.
    Returns 0–100.
    """
    keys = list(p1.keys())
    v1 = [p1[k] for k in keys]
    v2 = [p2[k] for k in keys]

    total = sum(abs(v1[i] - v2[i]) for i in range(len(keys)))
    max_total = sum(max(v1[i], v2[i]) for i in range(len(keys)))

    if max_total == 0:
        return 100.0  # Both empty files — identical structure

    return (1 - total / max_total) * 100


# ─────────────────────────────────────────────
#  LAYER 5 — Token Bag Similarity
#  Catches reordered statements using multiset comparison
# ─────────────────────────────────────────────

def get_token_bag(tree):
    """
    Returns a Counter of all node type names (unordered).
    Two files with reordered functions/statements
    will have the same token bag.
    """
    return Counter(type(node).__name__ for node in ast.walk(tree))


def token_bag_similarity(bag1, bag2):
    """
    Overlap coefficient between two token bags.
    Returns 0–100.
    """
    if not bag1 or not bag2:
        return 0.0

    intersection = sum((bag1 & bag2).values())
    smaller = min(sum(bag1.values()), sum(bag2.values()))

    return (intersection / smaller) * 100 if smaller > 0 else 0.0


# ─────────────────────────────────────────────
#  MAIN: ast_similarity()
#  Called by plagiarism.py — drop-in replacement
# ─────────────────────────────────────────────

def ast_similarity(code1: str, code2: str) -> float:
    """
    5-layer AST similarity score (0–100).

    Layers:
      1. Normalized AST dump (SequenceMatcher) — 25%
      2. Node type sequence comparison           — 20%
      3. Subtree fingerprint Jaccard             — 30%
      4. Control flow profile                    — 15%
      5. Token bag overlap                       — 10%

    Returns weighted hybrid score.
    """
    try:
        # ✅ BUG FIX 3: Use _get_normalized_tree() which deep copies
        # before normalizing — same file now gives 100% correctly
        tree1 = ast.parse(code1)
        tree2 = ast.parse(code2)

        norm_tree1 = _get_normalized_tree(code1)
        norm_tree2 = _get_normalized_tree(code2)

        # ── Layer 1: Normalized AST dump ──
        dump1 = ast.dump(norm_tree1)
        dump2 = ast.dump(norm_tree2)
        l1 = SequenceMatcher(None, dump1, dump2).ratio() * 100

        # ── Layer 2: Node sequence ──
        seq1 = get_node_sequence(norm_tree1)
        seq2 = get_node_sequence(norm_tree2)
        l2 = SequenceMatcher(None, seq1, seq2).ratio() * 100

        # ── Layer 3: Subtree fingerprints ──
        h1 = get_subtree_hashes(norm_tree1)
        h2 = get_subtree_hashes(norm_tree2)
        l3 = fingerprint_similarity(h1, h2)

        # ── Layer 4: Control flow profile ──
        p1 = get_control_flow_profile(tree1)
        p2 = get_control_flow_profile(tree2)
        l4 = profile_similarity(p1, p2)

        # ── Layer 5: Token bag ──
        b1 = get_token_bag(norm_tree1)
        b2 = get_token_bag(norm_tree2)
        l5 = token_bag_similarity(b1, b2)

        # ── Weighted final score ──
        score = (
            l1 * 0.25 +
            l2 * 0.20 +
            l3 * 0.30 +
            l4 * 0.15 +
            l5 * 0.10
        )

        return round(score, 2)

    except SyntaxError:
        return 0.0
    except Exception:
        return 0.0


# ─────────────────────────────────────────────
#  BONUS: get_detailed_breakdown()
#  Call this from app.py for per-layer score display
# ─────────────────────────────────────────────

def get_detailed_breakdown(code1: str, code2: str) -> dict:
    """
    Returns per-layer scores for display in UI.
    Use this to show teachers WHY the score is high.
    """
    try:
        tree1 = ast.parse(code1)
        tree2 = ast.parse(code2)

        # ✅ Uses _get_normalized_tree — deep copy safe, same file = 100%
        norm_tree1 = _get_normalized_tree(code1)
        norm_tree2 = _get_normalized_tree(code2)

        dump1 = ast.dump(norm_tree1)
        dump2 = ast.dump(norm_tree2)

        l1 = SequenceMatcher(None, dump1, dump2).ratio() * 100

        seq1 = get_node_sequence(norm_tree1)
        seq2 = get_node_sequence(norm_tree2)
        l2 = SequenceMatcher(None, seq1, seq2).ratio() * 100

        h1 = get_subtree_hashes(norm_tree1)
        h2 = get_subtree_hashes(norm_tree2)
        l3 = fingerprint_similarity(h1, h2)

        p1 = get_control_flow_profile(tree1)
        p2 = get_control_flow_profile(tree2)
        l4 = profile_similarity(p1, p2)

        b1 = get_token_bag(norm_tree1)
        b2 = get_token_bag(norm_tree2)
        l5 = token_bag_similarity(b1, b2)

        final = round(l1*0.25 + l2*0.20 + l3*0.30 + l4*0.15 + l5*0.10, 2)

        # ── Smart flags ──
        flags = []

        # Text similarity from plagiarism.py (approx via dump ratio)
        raw_text_ratio = SequenceMatcher(None, code1, code2).ratio() * 100
        if l1 > 85 and raw_text_ratio < 60:
            flags.append("Variable/function renaming detected")

        if l4 > 90 and l3 > 80:
            flags.append("Identical control flow structure")

        if l3 > 90:
            flags.append("Matching code blocks found (copy-paste suspected)")

        if l2 > 90 and raw_text_ratio < 50:
            flags.append("Statement reordering detected")

        p1_vals = list(p1.values())
        p2_vals = list(p2.values())
        if p1_vals == p2_vals and sum(p1_vals) > 0:
            flags.append("Exact loop/branch count match")

        if not flags and final > 70:
            flags.append("General structural similarity")

        # ── Verdict ──
        if final >= 80:
            verdict = "High — likely plagiarised"
        elif final >= 50:
            verdict = "Moderate — manual review recommended"
        else:
            verdict = "Low — likely original"

        return {
            "normalized_ast":       round(l1, 2),
            "node_sequence":        round(l2, 2),
            "subtree_fingerprint":  round(l3, 2),
            "control_flow":         round(l4, 2),
            "token_bag":            round(l5, 2),
            "final_score":          final,
            "verdict":              verdict,
            "flags":                flags
        }

    except Exception as e:
        return {
            "normalized_ast": 0, "node_sequence": 0,
            "subtree_fingerprint": 0, "control_flow": 0,
            "token_bag": 0, "final_score": 0,
            "verdict": "Error during analysis",
            "flags": [str(e)]
        }
