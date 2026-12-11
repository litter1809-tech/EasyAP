"""AP score estimation, adaptive rating updates, and SymPy answer checks."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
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

_RATING_CUTOFFS: tuple[tuple[float, int], ...] = (
    (900.0, 1),
    (1100.0, 2),
    (1300.0, 3),
    (1500.0, 4),
)

_SAFE_EXPR_RE = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s]+$")
_SCIENTIFIC_RE = re.compile(r"(?<=\d)[eE]([+-]?\d+)")
_TRANSFORMS = standard_transformations + (
    convert_xor,
    implicit_multiplication_application,
)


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


def estimated_ap_score(rating: float) -> int:
    """Map a course Elo rating to an estimated AP score from 1 to 5."""
    for cutoff, score in _RATING_CUTOFFS:
        if float(rating) < cutoff:
            return score
    return 5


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


def _parse_expression(text: str) -> sp.Expr:
    normalized = _normalize_expression(text)
    if not normalized or "__" in normalized or not _SAFE_EXPR_RE.fullmatch(normalized):
        raise ValueError("Expression contains unsupported characters.")
    return parse_expr(
        normalized,
        transformations=_TRANSFORMS,
        evaluate=True,
        local_dict={},
    )


def _numeric_match(left: sp.Expr, right: sp.Expr) -> bool:
    difference = sp.simplify(left - right)
    symbols = sorted(difference.free_symbols, key=str)
    if not symbols:
        try:
            value = complex(sp.N(difference))
        except (TypeError, ValueError):
            return False
        return isfinite(value.real) and isfinite(value.imag) and abs(value) < 1e-8

    samples = (0.37, 0.81, 1.27, 2.11, -0.73)
    for sample in samples:
        substitutions = {
            symbol: sp.Float(sample + index)
            for index, symbol in enumerate(symbols)
        }
        try:
            value = complex(sp.N(difference.subs(substitutions)))
        except (TypeError, ValueError, ZeroDivisionError):
            return False
        if abs(value) > 1e-7:
            return False
    return True


def is_equivalent(user_input: str, expected: str) -> bool:
    """Return True when two math expressions are algebraically or numerically equivalent."""
    try:
        left = _parse_expression(user_input)
        right = _parse_expression(expected)
    except (sp.SympifyError, SyntaxError, TypeError, ValueError):
        return False

    try:
        if sp.simplify(left - right) == 0:
            return True
    except (TypeError, ValueError, NotImplementedError):
        pass
    return _numeric_match(left, right)


def check_frq_answer(user_input: str, accepted_answers: Sequence[str] | None) -> bool:
    """Check a free-response answer against every accepted exact expression."""
    if not user_input or not accepted_answers:
        return False
    return any(is_equivalent(user_input, accepted) for accepted in accepted_answers)


def select_adaptive_question(
    questions: Iterable[dict[str, Any]],
    user_rating: float,
    seen_ids: set[str],
) -> dict[str, Any] | None:
    """Pick the unseen question whose Elo rating is closest to the user."""
    candidates = [question for question in questions if question.get("id")]
    if not candidates:
        return None
    unseen = [q for q in candidates if str(q.get("id")) not in seen_ids]
    pool = unseen or candidates

    def distance(question: dict[str, Any]) -> tuple[float, str]:
        item_rating = float(question.get("elo_rating") or DEFAULT_RATING)
        return abs(item_rating - float(user_rating)), str(question.get("id"))

    return min(pool, key=distance)


def _attempt_question(attempt: dict[str, Any]) -> dict[str, Any]:
    question = attempt.get("questions")
    if isinstance(question, list):
        return question[0] if question else {}
    return question if isinstance(question, dict) else {}


def summarize_attempts(
    attempts: Sequence[dict[str, Any]],
    progress: dict[str, Any] | None = None,
) -> CourseSummary:
    """Build a course-filtered AP score and weak-unit summary from attempts."""
    progress = progress or {}
    ordered = sorted(attempts, key=lambda row: str(row.get("created_at") or ""))
    correct_count = int(progress.get("correct_count") or sum(bool(row.get("is_correct")) for row in ordered))
    attempts_count = int(progress.get("attempts_count") or len(ordered))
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
        question = _attempt_question(row)
        try:
            unit_number = int(question.get("unit_number"))
        except (TypeError, ValueError):
            continue
        totals = unit_totals.setdefault(unit_number, {"correct": 0, "attempts": 0})
        totals["attempts"] += 1
        if row.get("is_correct"):
            totals["correct"] += 1

    rating = float(progress.get("rating") or DEFAULT_RATING)
    ap_score = estimated_ap_score(rating) if attempts_count >= MIN_ATTEMPTS_FOR_SCORE else None
    last_attempt_at = ordered[-1].get("created_at") if ordered else None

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
