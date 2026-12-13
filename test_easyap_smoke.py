"""Offline smoke tests for EasyAP accuracy scoring, LaTeX, and UI text helpers."""

from formatting import format_math_markdown
from scoring import (
    accuracy_from_progress,
    ap_score_from_accuracy,
    check_frq_answer,
    clamp_elapsed_seconds,
    is_equivalent,
    mcq_is_correct,
    select_adaptive_question,
    summarize_attempts,
    target_rating_for_accuracy,
    update_rating,
)
from supabase_client import format_eastern, parse_utc
from ui_theme import _resolve_image_source, course_unit_labels, plain_math


def test_accuracy_and_ap_score() -> None:
    assert accuracy_from_progress({"attempts_count": 4, "correct_count": 3}) == 75.0
    assert accuracy_from_progress({"attempts_count": 0, "correct_count": 0}) == 0.0
    values = (0, 49.9, 50, 64.9, 65, 79.9, 80, 89.9, 90, 100)
    assert [ap_score_from_accuracy(value) for value in values] == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    assert ap_score_from_accuracy(66.0, "ap-physics-c-mech") == 5
    assert ap_score_from_accuracy(76.0, "ap-chemistry") == 5
    assert ap_score_from_accuracy(76.0, "ap-us-history") == 4
    assert ap_score_from_accuracy(83.0, "ap-us-history") == 5


def test_rolling_window_ap_score() -> None:
    early = [{"is_correct": False, "created_at": f"2026-12-10T00:{i:02d}:00Z"} for i in range(20)]
    recent = [{"is_correct": True, "created_at": f"2026-12-11T00:{i:02d}:00Z"} for i in range(30)]
    summary = summarize_attempts(early + recent, course_slug="ap-physics-c-mech")
    assert summary.accuracy_pct == 60.0
    assert summary.estimated_ap_score == 5


def test_resolve_image_source() -> None:
    assert _resolve_image_source(None) is None
    assert _resolve_image_source("https://example.com/chart.png") == "https://example.com/chart.png"
    assert _resolve_image_source("assets/diagrams/ap-physics-1/p1-vis-vt-01.png") is not None
    assert _resolve_image_source("assets/diagrams/does-not-exist.png") is None


def test_summary_uses_accuracy() -> None:
    attempts = [
        {
            "is_correct": True,
            "created_at": "2026-12-11T00:00:00Z",
            "questions": {"unit_number": 1},
        },
        {
            "is_correct": False,
            "created_at": "2026-12-11T00:01:00Z",
            "questions": {"unit_number": 1},
        },
    ]
    progress = {
        "attempts_count": 5,
        "correct_count": 4,
        "current_streak": 1,
        "best_streak": 3,
    }
    summary = summarize_attempts(attempts, progress)
    assert summary.accuracy_pct == 80.0
    assert summary.estimated_ap_score == 4
    assert summary.unit_totals == {1: {"correct": 1, "attempts": 2}}


def test_adaptive_targeting() -> None:
    questions = [
        {"id": "easy", "elo_rating": 1000},
        {"id": "hard", "elo_rating": 1500},
    ]
    assert target_rating_for_accuracy(95, 10) == 1600.0
    assert target_rating_for_accuracy(85, 10) == 1450.0
    assert target_rating_for_accuracy(0, 0) == 1200.0
    assert select_adaptive_question(questions, 1600, set())["id"] == "hard"
    assert select_adaptive_question(questions, 1000, {"hard"})["id"] == "easy"
    assert select_adaptive_question(questions, 1600, set(), {"hard"})["id"] == "easy"
    assert select_adaptive_question(questions, 1600, set(), {"easy", "hard"})["id"] == "hard"
    tied = [{"id": f"q{i}", "elo_rating": 1500} for i in range(12)]
    picks = {select_adaptive_question(tied, 1500, set(), seed=s)["id"] for s in range(1, 20)}
    assert len(picks) > 1


def test_answer_checks() -> None:
    assert mcq_is_correct("c", "C")
    assert not mcq_is_correct("A", "C")
    assert check_frq_answer("2*10^-5", ["2e-5"])
    assert check_frq_answer("x^2", ["x*x"])
    assert not check_frq_answer("0.00003", ["0.00002"])


def test_latex_rendering() -> None:
    assert format_math_markdown("5^6") == "$5^{6}$"
    assert format_math_markdown("x^2 - 9") == "$x^{2}$ - 9"
    assert format_math_markdown("m/s^2") == "m/$s^{2}$"
    assert format_math_markdown("(1/2)^n") == "$(1/2)^{n}$"
    assert format_math_markdown("2e-5") == "$2 \\times 10^{-5}$"
    assert format_math_markdown("2*10^-5") == "$2 \\times 10^{-5}$"
    assert format_math_markdown("sqrt(100)") == "$\\sqrt{100}$"
    assert format_math_markdown("sqrt(2 g h)") == "$\\sqrt{2 g h}$"
    assert format_math_markdown("sqrt(2 * 10 * 5)") == "$\\sqrt{2 \\cdot 10 \\cdot 5}$"
    assert format_math_markdown("sin(pi/6)") == "$\\sin(\\pi/6)$"
    assert format_math_markdown("cos(60)") == "$\\cos(60)$"
    assert format_math_markdown("ln(x^2 + 1)") == "$\\ln(x^{2} + 1)$"
    assert format_math_markdown("lim_{x -> 3}") == "$\\lim_{x \\to 3}$"
    assert format_math_markdown("to infinity") == "to $\\infty$"
    assert (
        format_math_markdown("Evaluate the definite integral of 3x^2 from x = 0 to x = 2.")
        == "Evaluate $\\int_{0}^{2} 3x^{2}\\,dx$."
    )
    assert (
        format_math_markdown("What is the antiderivative of x e^x with respect to x?")
        == "What is $\\int x e^{x}\\,dx$?"
    )
    assert (
        format_math_markdown("An antiderivative of 3x^2 is x^3.")
        == "$\\int 3x^{2}\\,dx = x^{3} + C$."
    )
    assert (
        format_math_markdown("The geometric series sum from n = 1 to infinity of (1/2)^n.")
        == "The geometric series $\\sum_{n=1}^{\\infty} (1/2)^{n}$."
    )
    assert (
        format_math_markdown("Write the product from k = 1 to n of k.")
        == "Write the $\\prod_{k=1}^{n} k$."
    )
    assert (
        format_math_markdown("Find the derivative of sin(x^2) with respect to x.")
        == "Find $\\frac{d}{dx}\\left(\\sin(x^{2})\\right)$."
    )
    assert (
        format_math_markdown("Evaluate the limit of (x^2 - 9)/(x - 3) as x approaches 3.")
        == "Evaluate $\\lim_{x \\to 3} (x^{2} - 9)/(x - 3)$."
    )
    assert (
        format_math_markdown("What is the value of sum after this loop?")
        == "What is the value of sum after this loop?"
    )
    dollar = chr(36)
    existing = f"{dollar}x^2{dollar}"
    assert format_math_markdown(existing) == existing
    assert format_math_markdown("7.2e6 N/C") == "$7.2 \\times 10^{6}$ N/C"
    assert format_math_markdown("60 degrees and 10 ohm") == "$60^\\circ$ and 10 $\\Omega$"
    assert format_math_markdown("2 microcoulombs") == "2 $\\mu\\text{C}$"
    assert format_math_markdown("theta and Delta") == "$\\theta$ and $\\Delta$"
    assert format_math_markdown("x not equal to 3") == "x $\\neq$ 3"
    assert format_math_markdown("f inverse of 7") == "$f^{-1}(7)$"
    assert format_math_markdown("F_net = m a") == "$F_{net}$ = m a"


def test_plain_math_button_labels() -> None:
    assert plain_math("2.5 m/s^2") == "2.5 m/s²"
    assert plain_math("sqrt(3)/2") == "√(3)/2"
    assert plain_math("e^x(x - 1) + C") == "eˣ(x - 1) + C"
    assert plain_math("2*10^-5") == "2×10⁻⁵"
    assert plain_math("7.2e6 N/C") == "7.2×10⁶ N/C"
    assert plain_math("2e-5") == "2×10⁻⁵"
    assert plain_math("60 degrees") == "60°"
    assert plain_math("10 ohm") == "10 Ω"
    assert plain_math("2 microcoulombs") == "2 μC"
    assert plain_math("theta + pi") == "θ + π"
    assert plain_math("x not equal to 3") == "x ≠ 3"
    assert plain_math("$x^{2}$") == "x²"
    assert plain_math("x_1") == "x₁"
    assert plain_math("a_n") == "aₙ"
    assert plain_math("e^(-1)") == "e⁻¹"
    assert plain_math("5*e^(2)") == "5×e²"
    assert plain_math("-2*sqrt(pi)") == "-2×√(π)"
    assert plain_math("4*sqrt(3)/3") == "4×√(3)/3"
    assert plain_math("The limit does not exist") == "The limit does not exist"
    assert plain_math("") == ""
    assert plain_math(None) == ""


def test_sympy_security_and_math_edges() -> None:
    assert not is_equivalent("eval(x)", "x")
    assert not is_equivalent("exit()", "0")
    assert not is_equivalent("x.__class__", "x")
    assert not is_equivalent("x.real", "x")
    assert not is_equivalent("9^9^9", "0")
    assert not is_equivalent("2^10000", "0")
    assert is_equivalent("e^x", "exp(x)")
    assert is_equivalent("ln(x^2)", "2*ln(x)")
    assert is_equivalent("sin(pi/6)", "1/2")


def test_elo_and_zero_progress_edges() -> None:
    assert clamp_elapsed_seconds(float("nan")) == 0
    assert clamp_elapsed_seconds(-5) == 0
    assert clamp_elapsed_seconds(9999) == 3600

    fast_rating, fast_rd = update_rating(1200.0, 250.0, 1200.0, True, 30)
    slow_rating, _ = update_rating(1200.0, 250.0, 1200.0, True, 200)
    wrong_rating, _ = update_rating(1200.0, 250.0, 1200.0, False, 30)
    assert fast_rating > slow_rating > 1200.0 > wrong_rating
    assert fast_rd < 250.0

    summary = summarize_attempts(
        [],
        {
            "attempts_count": 5,
            "correct_count": 0,
            "current_streak": 0,
            "best_streak": 0,
            "last_attempt_at": "2026-12-11T00:00:00Z",
        },
    )
    assert summary.attempts_count == 5
    assert summary.correct_count == 0
    assert summary.accuracy_pct == 0.0
    assert summary.estimated_ap_score == 1
    assert summary.last_attempt_at == "2026-12-11T00:00:00Z"


def test_time_and_unit_label_helpers() -> None:
    assert parse_utc("") is None
    assert parse_utc("not-a-date") is None
    assert format_eastern("2026-07-01T16:00:00Z", "%H:%M %Z") == "12:00 EDT"
    assert format_eastern(None) == "No attempts yet"
    assert course_unit_labels({"unit_titles": {"2": "B", "1": "A"}}) == {
        1: "Unit 1: A",
        2: "Unit 2: B",
    }


def main() -> None:
    tests = (
        test_accuracy_and_ap_score,
        test_summary_uses_accuracy,
        test_adaptive_targeting,
        test_answer_checks,
        test_latex_rendering,
        test_plain_math_button_labels,
        test_sympy_security_and_math_edges,
        test_elo_and_zero_progress_edges,
        test_time_and_unit_label_helpers,
    )
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"PASS {len(tests)} test groups")


if __name__ == "__main__":
    main()
