"""Accuracy-based AP estimation, adaptive targeting, and SymPy answer checks."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
import hashlib
from math import isfinite, isnan
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

MIN_ATTEMPTS_FOR_SCORE = 5
DEFAULT_RATING = 1200.0
DEFAULT_RD = 250.0
TARGET_SECONDS = 90

_ACCURACY_CUTOFFS: tuple[tuple[float, int], ...] = (
    (50.0, 1),
    (65.0, 2),
    (80.0, 3),
    (90.0, 4),
)
_RECENT_WINDOW = 30
_CURVE_STEM_HARD: tuple[tuple[float, int], ...] = ((25.0, 1), (38.0, 2), (50.0, 3), (65.0, 4))
_CURVE_STEM_STD: tuple[tuple[float, int], ...] = ((32.0, 1), (45.0, 2), (60.0, 3), (75.0, 4))
_CURVE_HUMANITIES: tuple[tuple[float, int], ...] = ((38.0, 1), (52.0, 2), (68.0, 3), (82.0, 4))
_COURSE_CURVES: dict[str, tuple[tuple[float, int], ...]] = {
    "ap-physics-c-mech": _CURVE_STEM_HARD,
    "ap-physics-c-em": _CURVE_STEM_HARD,
    "ap-calc-bc": _CURVE_STEM_HARD,
    "ap-physics-1": _CURVE_STEM_HARD,
    "ap-calc-ab": _CURVE_STEM_STD,
    "ap-chemistry": _CURVE_STEM_STD,
    "ap-biology": _CURVE_STEM_STD,
    "ap-statistics": _CURVE_STEM_STD,
    "ap-precalculus": _CURVE_STEM_STD,
    "ap-csa": _CURVE_STEM_STD,
    "ap-microeconomics": _CURVE_STEM_STD,
    "ap-macroeconomics": _CURVE_STEM_STD,
    "ap-us-history": _CURVE_HUMANITIES,
    "ap-world-history": _CURVE_HUMANITIES,
    "ap-us-gov": _CURVE_HUMANITIES,
    "ap-english-lang": _CURVE_HUMANITIES,
    "ap-psychology": _CURVE_HUMANITIES,
    "ap-csp": _CURVE_HUMANITIES,
}

_SAFE_EXPR_RE = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s]+$")
_ATTR_ACCESS_RE = re.compile(r"[A-Za-z]\.|\.[A-Za-z]")
_SCIENTIFIC_RE = re.compile(r"(?<=\d)[eE]([+-]?\d+)")
_MAX_EXPR_LEN = 120
_MAX_AST_NODES = 64
_MAX_EXPONENT = 1000
_TRANSFORMS = standard_transformations + (
    convert_xor,
    implicit_multiplication_application,
)
_PARSE_GLOBALS: dict[str, Any] = {
    "__builtins__": None,
    "Symbol": sp.Symbol,
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Add": sp.Add,
    "Mul": sp.Mul,
    "Pow": sp.Pow,
    "Function": sp.Function,
}
_PARSE_LOCALS: dict[str, Any] = {
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
    "oo": sp.oo,
    "inf": sp.oo,
    "sqrt": sp.sqrt,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "sec": sp.sec,
    "csc": sp.csc,
    "cot": sp.cot,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "arcsin": sp.asin,
    "arccos": sp.acos,
    "arctan": sp.atan,
    "ln": sp.log,
    "log": sp.log,
    "exp": sp.exp,
    "abs": sp.Abs,
    "Abs": sp.Abs,
}


@dataclass(frozen=True)
class CourseSummary:
    """Course-filtered performance summary used by dashboard cards and charts."""

    attempts_count: int = 0
    correct_count: int = 0
    accuracy_pct: float = 0.0
    current_streak: int = 0
    best_streak: int = 0
    estimated_ap_score: int | None = None
    last_attempt_at: str | None = None
    unit_totals: dict[int, dict[str, int]] = field(default_factory=dict)


def clamp_elapsed_seconds(seconds: float) -> int:
    """Clamp elapsed seconds to the database check range."""
    if isnan(seconds):
        return 0
    return max(0, min(3600, round(seconds)))


def expected_score(user_rating: float, item_rating: float) -> float:
    """Return the logistic Elo expectation for a user against an item."""
    return 1.0 / (1.0 + 10.0 ** ((item_rating - user_rating) / 400.0))


def update_rating(
    rating: float,
    rd: float,
    item_rating: float,
    is_correct: bool,
    elapsed_seconds: float,
    target_seconds: int = TARGET_SECONDS,
) -> tuple[float, float]:
    """Update a course Elo rating and return the new rating and rating deviation."""
    clamped_elapsed = clamp_elapsed_seconds(elapsed_seconds)
    if is_correct:
        observed = 0.75 if clamped_elapsed > 1.5 * max(1, target_seconds) else 1.0
    else:
        observed = 0.0
    k_step = max(24.0, float(rd) * 0.35)
    delta = k_step * (observed - expected_score(float(rating), float(item_rating)))
    new_rating = max(800.0, min(1900.0, float(rating) + delta))
    new_rd = max(55.0, float(rd) * 0.90)
    return new_rating, new_rd


def ap_score_from_accuracy(accuracy_pct: float, course_slug: str | None = None) -> int:
    """Map course accuracy (0-100%) to an estimated AP score (1-5) using course curves."""
    cutoffs = _COURSE_CURVES.get(course_slug or "", _ACCURACY_CUTOFFS)
    for cutoff, score in cutoffs:
        if float(accuracy_pct) < cutoff:
            return score
    return 5


def accuracy_from_progress(progress: dict[str, Any] | None) -> float:
    """Return course accuracy from stored progress counters."""
    progress = progress or {}
    attempts_count = int(progress.get("attempts_count") or 0)
    correct_count = int(progress.get("correct_count") or 0)
    return (100.0 * correct_count / attempts_count) if attempts_count else 0.0


def target_rating_for_accuracy(accuracy_pct: float, attempts_count: int) -> float:
    """Map accuracy to a target question Elo for adaptive selection."""
    if attempts_count <= 0:
        return DEFAULT_RATING
    if accuracy_pct < 50.0:
        return 1000.0
    if accuracy_pct < 65.0:
        return 1150.0
    if accuracy_pct < 80.0:
        return 1300.0
    if accuracy_pct < 90.0:
        return 1450.0
    return 1600.0


def mcq_is_correct(selected_answer: str | None, correct_answer: str | None) -> bool:
    """Compare one MCQ key to the seeded answer key."""
    if not selected_answer or not correct_answer:
        return False
    return str(selected_answer).strip().upper() == str(correct_answer).strip().upper()


def _normalize_expression(text: str) -> str:
    normalized = str(text).strip()
    normalized = normalized.replace("−", "-").replace("×", "*").replace("÷", "/")
    normalized = normalized.replace("π", "pi")
    normalized = _SCIENTIFIC_RE.sub(r"*10**(\1)", normalized)
    return normalized


def _validate_expr_tree(expr: sp.Basic) -> None:
    nodes = 0
    for node in sp.preorder_traversal(expr):
        nodes += 1
        if nodes > _MAX_AST_NODES:
            raise ValueError("Expression is too complex.")
        if not isinstance(node, sp.Expr):
            raise ValueError("Unsupported expression node.")
        if isinstance(node, sp.Pow):
            if isinstance(node.exp, sp.Pow):
                raise ValueError("Nested exponents are not allowed.")
            if node.exp.is_number:
                try:
                    exp_val = float(sp.N(node.exp))
                except (TypeError, ValueError):
                    raise ValueError("Unsupported exponent.") from None
                if not isfinite(exp_val) or abs(exp_val) > _MAX_EXPONENT:
                    raise ValueError("Exponent out of bounds.")


def _parse_expression(text: str) -> sp.Expr:
    normalized = _normalize_expression(text)
    if (
        not normalized
        or len(normalized) > _MAX_EXPR_LEN
        or "__" in normalized
        or _ATTR_ACCESS_RE.search(normalized)
        or not _SAFE_EXPR_RE.fullmatch(normalized)
    ):
        raise ValueError("Expression contains unsupported characters.")
    expr = parse_expr(
        normalized,
        transformations=_TRANSFORMS,
        evaluate=False,
        local_dict=_PARSE_LOCALS,
        global_dict=_PARSE_GLOBALS,
    )
    if not isinstance(expr, sp.Basic):
        raise ValueError("Expression must evaluate to a math object.")
    _validate_expr_tree(expr)
    return expr.doit()


def _numeric_match(difference: sp.Expr) -> bool:
    symbols = sorted(difference.free_symbols, key=str)
    if not symbols:
        try:
            value = complex(sp.N(difference))
        except (TypeError, ValueError):
            return False
        return isfinite(value.real) and isfinite(value.imag) and abs(value) < 1e-8

    samples = (0.37, 0.81, 1.27, 2.11, 3.19)
    for sample in samples:
        substitutions = {
            symbol: sp.Float(sample + index)
            for index, symbol in enumerate(symbols)
        }
        try:
            value = complex(sp.N(difference.subs(substitutions)))
        except (TypeError, ValueError, ZeroDivisionError):
            return False
        if not (isfinite(value.real) and isfinite(value.imag)) or abs(value) > 1e-7:
            return False
    return True


def is_equivalent(user_input: str, expected: str) -> bool:
    """Return True when two math expressions are algebraically or numerically equivalent."""
    try:
        left = _parse_expression(user_input)
        right = _parse_expression(expected)
    except (sp.SympifyError, SyntaxError, TypeError, ValueError, NameError, AttributeError):
        return False

    difference = left - right
    try:
        difference = sp.simplify(difference)
        if difference == 0:
            return True
    except (TypeError, ValueError, NotImplementedError):
        pass
    return _numeric_match(difference)


def check_frq_answer(user_input: str, accepted_answers: Sequence[str] | None) -> bool:
    """Check a free-response answer against every accepted exact expression."""
    if not user_input or not accepted_answers:
        return False
    return any(is_equivalent(user_input, accepted) for accepted in accepted_answers)


def select_adaptive_question(
    questions: Iterable[dict[str, Any]],
    target_rating: float,
    seen_ids: set[str],
    mastered_ids: set[str] | None = None,
    seed: int | None = None,
) -> dict[str, Any] | None:
    """Pick the unseen, unmastered question whose Elo is closest to the accuracy target."""
    candidates = [question for question in questions if question.get("id")]
    if not candidates:
        return None
    mastered = mastered_ids or set()
    unmastered = [q for q in candidates if str(q.get("id")) not in mastered]
    active_pool = unmastered or candidates
    unseen = [q for q in active_pool if str(q.get("id")) not in seen_ids]
    pool = unseen or active_pool

    def distance(question: dict[str, Any]) -> tuple[float, str]:
        item_rating = float(question.get("elo_rating") or DEFAULT_RATING)
        qid = str(question.get("id"))
        if seed is None:
            return abs(item_rating - float(target_rating)), qid
        digest = hashlib.blake2b(f"{seed}:{qid}".encode(), digest_size=8).digest()
        jitter = (int.from_bytes(digest[:2], "big") % 101) - 50
        return abs((item_rating + jitter) - float(target_rating)), digest.hex()

    return min(pool, key=distance)


def attempt_question(attempt: dict[str, Any]) -> dict[str, Any]:
    """Extract the joined question dict from a Supabase attempt row."""
    question = attempt.get("questions")
    if isinstance(question, list):
        return question[0] if question else {}
    return question if isinstance(question, dict) else {}


def summarize_attempts(
    attempts: Sequence[dict[str, Any]],
    progress: dict[str, Any] | None = None,
    course_slug: str | None = None,
) -> CourseSummary:
    """Build a course-filtered AP score and weak-unit summary from attempts."""
    progress = progress or {}
    ordered = sorted(attempts, key=lambda row: str(row.get("created_at") or ""))
    raw_correct = progress.get("correct_count")
    correct_count = (
        int(raw_correct)
        if raw_correct is not None
        else sum(bool(row.get("is_correct")) for row in ordered)
    )
    raw_attempts = progress.get("attempts_count")
    attempts_count = int(raw_attempts) if raw_attempts is not None else len(ordered)
    accuracy_pct = (100.0 * correct_count / attempts_count) if attempts_count else 0.0

    current_streak = int(progress.get("current_streak") or 0)
    if progress.get("current_streak") is None:
        current_streak = 0
        for row in reversed(ordered):
            if not row.get("is_correct"):
                break
            current_streak += 1

    unit_totals: dict[int, dict[str, int]] = {}
    for row in ordered:
        question = attempt_question(row)
        try:
            unit_number = int(question.get("unit_number"))
        except (TypeError, ValueError):
            continue
        totals = unit_totals.setdefault(unit_number, {"correct": 0, "attempts": 0})
        totals["attempts"] += 1
        if row.get("is_correct"):
            totals["correct"] += 1

    if len(ordered) >= MIN_ATTEMPTS_FOR_SCORE:
        recent = ordered[-_RECENT_WINDOW:]
        score_accuracy = 100.0 * sum(bool(row.get("is_correct")) for row in recent) / len(recent)
    else:
        score_accuracy = accuracy_pct

    ap_score = (
        ap_score_from_accuracy(score_accuracy, course_slug=course_slug)
        if attempts_count >= MIN_ATTEMPTS_FOR_SCORE
        else None
    )
    last_attempt_at = (
        ordered[-1].get("created_at") if ordered else progress.get("last_attempt_at")
    )

    return CourseSummary(
        attempts_count=attempts_count,
        correct_count=correct_count,
        accuracy_pct=accuracy_pct,
        current_streak=current_streak,
        best_streak=int(progress.get("best_streak") or 0),
        estimated_ap_score=ap_score,
        last_attempt_at=str(last_attempt_at) if last_attempt_at else None,
        unit_totals=unit_totals,
    )
