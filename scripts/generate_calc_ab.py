"""Generate and SymPy-verify 300 original AP Calculus AB questions across all 8 CED units."""

from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from formatting import format_math_markdown
from scoring import check_frq_answer, is_equivalent
from ui_theme import plain_math

x, t, y = sp.symbols("x t y", real=True)
OUT_SQL = ROOT / "supabase" / "migrations" / "20261213153000_seed_ap_calc_ab_300.sql"


def fmt_val(expr: sp.Expr | int | float) -> str:
    """Format a SymPy value into clean plain-math text suitable for MCQ buttons and FRQ."""
    val = sp.simplify(sp.nsimplify(sp.sympify(expr), rational=True))
    if val == sp.oo:
        return "infinity"
    if val == -sp.oo:
        return "-infinity"
    s = str(val)
    s = s.replace("**", "^").replace("log(", "ln(").replace("exp(", "e^(")
    return s


def fmt_frq_accepted(expr: sp.Expr | int | float) -> list[str]:
    """Return SymPy-parseable accepted answer strings for an FRQ checkpoint."""
    val = sp.simplify(sp.sympify(expr))
    exact = str(val).replace("**", "^").replace("log(", "ln(")
    accepted = [exact]
    if val.is_Rational and not val.is_Integer:
        dec = f"{float(val):.6g}"
        if dec not in accepted and abs(float(dec) - float(val)) < 1e-9:
            accepted.append(dec)
    return accepted


def make_mcq(
    seed_key: str,
    unit: int,
    topic: str,
    elo: int,
    prompt: str,
    correct_text: str,
    distractors: list[str],
    explanation: str,
    *,
    qtype: str = "mcq",
    sympy_verified: bool = True,
) -> dict:
    # Deduplicate distractors and ensure none match correct_text (textually or mathematically)
    seen_texts = [correct_text]
    seen_pm = {plain_math(correct_text)}
    clean_d: list[str] = []

    def _is_dup(cand: str) -> bool:
        pm = plain_math(cand)
        if pm in seen_pm:
            return True
        return any(is_equivalent(cand, prev) for prev in seen_texts)

    for d in distractors:
        if d.strip() and not _is_dup(d):
            seen_texts.append(d)
            seen_pm.add(plain_math(d))
            clean_d.append(d)
    if len(clean_d) < 3:
        try:
            base = sp.nsimplify(sp.sympify(correct_text.replace("^", "**")), rational=True)
            for delta in (1, -1, 2, -2, 3, -3, 4, -4):
                cand = fmt_val(base + delta)
                if not _is_dup(cand):
                    seen_texts.append(cand)
                    seen_pm.add(plain_math(cand))
                    clean_d.append(cand)
                if len(clean_d) >= 3:
                    break
        except Exception:
            pass
    if len(clean_d) < 3:
        raise ValueError(f"{seed_key}: need 3 distinct distractors, got {clean_d} vs {correct_text}")

    rng = random.Random(int(hashlib.sha256(seed_key.encode()).hexdigest()[:8], 16))
    options = [correct_text] + clean_d[:3]
    rng.shuffle(options)
    keys = ["A", "B", "C", "D"]
    choices = [{"key": k, "text": txt} for k, txt in zip(keys, options)]
    correct_key = keys[options.index(correct_text)]
    return {
        "seed_key": seed_key,
        "course_slug": "ap-calc-ab",
        "unit_number": unit,
        "topic_tag": topic,
        "elo_rating": elo,
        "question_type": qtype,
        "prompt_md": prompt,
        "choices_json": choices,
        "correct_answer": correct_key,
        "accepted_answers_json": None,
        "explanation_steps_md": explanation,
        "sympy_verified": sympy_verified,
    }


def make_frq(
    seed_key: str,
    unit: int,
    topic: str,
    elo: int,
    prompt: str,
    answer_expr: sp.Expr | int | float,
    explanation: str,
) -> dict:
    accepted = fmt_frq_accepted(answer_expr)
    return {
        "seed_key": seed_key,
        "course_slug": "ap-calc-ab",
        "unit_number": unit,
        "topic_tag": topic,
        "elo_rating": elo,
        "question_type": "frq_checkpoint",
        "prompt_md": prompt,
        "choices_json": None,
        "correct_answer": None,
        "accepted_answers_json": accepted,
        "explanation_steps_md": explanation,
        "sympy_verified": True,
    }


# ---------------------------------------------------------------------------
# Unit 1: Limits and Continuity (36 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. Factoring 0/0 limits (6: 4 mcq, 2 frq)
    params_1a = [
        (2, 5, 1100, False), (3, -4, 1200, False), (-2, 7, 1300, False),
        (4, 3, 1350, False), (5, -2, 1400, True), (-3, 8, 1450, True),
    ]
    for i, (a, b, elo, is_frq) in enumerate(params_1a, 1):
        num = sp.expand((x - a) * (2 * x + b))
        den = sp.expand((x - a) * (x + a + 1))
        ans = sp.limit(num / den, x, a)
        prompt = f"Evaluate $\\lim_{{x \\to {a}}} \\frac{{{sp.latex(num)}}}{{{sp.latex(den)}}}$."
        expl = (
            f"Factor and cancel the common factor $(x - {a})$ before substituting $x = {a}$. "
            f"The numerator factors as $({sp.latex(x - a)})({sp.latex(2*x + b)})$ and the denominator as "
            f"$({sp.latex(x - a)})({sp.latex(x + a + 1)})$, giving $\\frac{{{2*a + b}}}{{{2*a + 1}}} = {sp.latex(ans)}$."
        )
        sk = f"ab-u1-factor-limit-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "algebraic-limits", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 1, "algebraic-limits", elo, prompt, fmt_val(ans),
                               [fmt_val(ans + 1), fmt_val(-ans), "Does not exist"], expl))

    # 1B. Conjugate / radical 0/0 limits (6: 4 mcq, 2 frq)
    params_1b = [
        (4, 1350, False), (9, 1400, False), (16, 1450, False),
        (25, 1500, False), (1, 1500, True), (36, 1550, True),
    ]
    for i, (a, elo, is_frq) in enumerate(params_1b, 1):
        k = sp.sqrt(a)
        expr = (sp.sqrt(x + a) - sp.sqrt(2 * a)) / (x - a)
        ans = sp.limit(expr, x, a)
        # Simpler clean radical: (sqrt(x) - k) / (x - a)
        expr2 = (sp.sqrt(x) - k) / (x - a)
        ans = sp.limit(expr2, x, a)
        prompt = f"Evaluate $\\lim_{{x \\to {a}}} \\frac{{\\sqrt{{x}} - {int(k)}}}{{x - {a}}}$."
        expl = (
            f"Multiply numerator and denominator by the conjugate $\\sqrt{{x}} + {int(k)}$ to remove the $0/0$ indeterminacy. "
            f"Canceling $(x - {a})$ leaves $\\frac{{1}}{{\\sqrt{{x}} + {int(k)}}}$, which approaches ${sp.latex(ans)}$ as $x \\to {a}$."
        )
        sk = f"ab-u1-conjugate-limit-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "algebraic-limits", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 1, "algebraic-limits", elo, prompt, fmt_val(ans),
                               [fmt_val(2 * ans), fmt_val(-ans), fmt_val(ans / 2), "0"], expl))

    # 1C. Trig limits (6: all hard)
    params_1c = [
        (5, 3, 1350), (7, 2, 1400), (4, 9, 1450),
        (6, 5, 1500), (8, 3, 1550), (3, 7, 1600),
    ]
    for i, (a, b, elo) in enumerate(params_1c, 1):
        if i % 2 == 1:
            expr = sp.sin(a * x) / (b * x)
            ans = sp.limit(expr, x, 0)
            prompt = f"Evaluate $\\lim_{{x \\to 0}} \\frac{{\\sin({a}x)}}{{{b}x}}$."
            expl = (
                f"Use the standard trigonometric limit $\\lim_{{u \\to 0}} \\frac{{\\sin u}}{{u}} = 1$. "
                f"Rewrite as $\\frac{{{a}}}{{{b}}} \\cdot \\frac{{\\sin({a}x)}}{{{a}x}}$, which approaches ${sp.latex(ans)}$."
            )
            distractors = [fmt_val(sp.Rational(b, a)), "0", "1"]
        else:
            expr = (1 - sp.cos(a * x)) / (b * x**2)
            ans = sp.limit(expr, x, 0)
            prompt = f"Evaluate $\\lim_{{x \\to 0}} \\frac{{1 - \\cos({a}x)}}{{{b}x^2}}$."
            expl = (
                f"Use $\\lim_{{u \\to 0}} \\frac{{1 - \\cos u}}{{u^2}} = \\frac{{1}}{{2}}$ (or L'Hopital's Rule twice). "
                f"Substituting $u = {a}x$ gives $\\frac{{{a}^2}}{{2 \\cdot {b}}} = {sp.latex(ans)}$."
            )
            distractors = [fmt_val(sp.Rational(a, b)), fmt_val(sp.Rational(a**2, b)), "0"]
        qs.append(make_mcq(f"ab-u1-trig-limit-{i:02d}", 1, "trig-limits", elo, prompt, fmt_val(ans), distractors, expl))

    # 1D. Limits at infinity (6: rational & radical)
    params_1d = [
        (6, 2, 1150, False), (-8, 4, 1350, False), (9, 3, 1450, True),
        (16, 2, 1500, True), (25, 5, 1550, True), (4, 3, 1600, True),
    ]
    for i, (a, b, elo, is_rad) in enumerate(params_1d, 1):
        if not is_rad:
            expr = (a * x**2 - 5 * x + 1) / (b * x**2 + 7)
            ans = sp.limit(expr, x, sp.oo)
            prompt = f"Evaluate $\\lim_{{x \\to \\infty}} \\frac{{{a}x^2 - 5x + 1}}{{{b}x^2 + 7}}$."
            expl = (
                f"For rational functions of equal degree, the limit at infinity is the ratio of leading coefficients. "
                f"Dividing numerator and denominator by $x^2$ yields $\\frac{{{a}}}{{{b}}} = {sp.latex(ans)}$."
            )
            distractors = [fmt_val(-ans), "0", "infinity"]
        else:
            # lim_{x -> -oo} sqrt(a*x^2 + 1) / (b*x - 3) -> -sqrt(a)/b (classic AP sign trap!)
            expr = sp.sqrt(a * x**2 + 1) / (b * x - 3)
            ans = sp.limit(expr, x, -sp.oo)
            prompt = f"Evaluate $\\lim_{{x \\to -\\infty}} \\frac{{\\sqrt{{{a}x^2 + 1}}}}{{{b}x - 3}}$."
            expl = (
                f"For $x < 0$, $\\sqrt{{x^2}} = |x| = -x$, which introduces a negative sign. "
                f"Dividing by $x$ gives $\\frac{{-\\sqrt{{{a} + 1/x^2}}}}{{{b} - 3/x}} \\to {sp.latex(ans)}$."
            )
            distractors = [fmt_val(-ans), fmt_val(sp.Rational(a, b)), "Does not exist"]
        qs.append(make_mcq(f"ab-u1-inf-limit-{i:02d}", 1, "limits-at-infinity", elo, prompt, fmt_val(ans), distractors, expl))

    # 1E. Piecewise continuity: find k (6: 4 mcq, 2 frq)
    params_1e = [
        (2, 3, 1, 1200, False), (3, 2, -5, 1300, False), (-1, 4, 2, 1400, False),
        (4, 1, -3, 1450, False), (2, 5, -4, 1500, True), (3, -2, 7, 1550, True),
    ]
    for i, (a, m, c, elo, is_frq) in enumerate(params_1e, 1):
        # f(x) = k*x + c for x <= a, m*x^2 - 1 for x > a
        k_sym = sp.Symbol("k")
        ans = sp.solve(sp.Eq(k_sym * a + c, m * a**2 - 1), k_sym)[0]
        prompt = (
            f"Let $f(x) = \\begin{{cases}} kx + ({c}) & x \\le {a} \\\\ {m}x^2 - 1 & x > {a} \\end{{cases}}$. "
            f"For what value of $k$ is $f$ continuous at $x = {a}$?"
        )
        expl = (
            f"Continuity at $x = {a}$ requires the left-hand limit, right-hand limit, and function value to agree. "
            f"Setting ${a}k + ({c}) = {m}({a})^2 - 1$ gives $k = {sp.latex(ans)}$."
        )
        sk = f"ab-u1-continuity-k-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "continuity", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 1, "continuity", elo, prompt, fmt_val(ans),
                               [fmt_val(ans + 1), fmt_val(ans - 2), fmt_val(-ans)], expl))

    # 1F. IVT & Discontinuity classification (6: stimulus / conceptual hard)
    ivt_items = [
        (
            "ab-u1-ivt-01", 1350, "ivt", "stimulus_mcq",
            "A continuous function $f$ satisfies $f(0) = -3$, $f(2) = 4$, and $f(5) = -1$. "
            "What is the minimum number of solutions to $f(x) = 0$ on $[0, 5]$ guaranteed by the Intermediate Value Theorem?",
            "2", ["0", "1", "3"],
            "The Intermediate Value Theorem guarantees at least one root on each interval where a continuous function changes sign. "
            "Since $f$ changes sign on $(0, 2)$ and again on $(2, 5)$, at least 2 roots are guaranteed."
        ),
        (
            "ab-u1-ivt-02", 1450, "ivt", "stimulus_mcq",
            "Let $f$ be continuous on $[1, 6]$ with $f(1) = 2$, $f(3) = 7$, and $f(6) = 3$. "
            "Which statement MUST be true?",
            "There exists c in (1, 6) such that f(c) = 5",
            ["f has a local maximum at x = 3", "f'(c) = 0 for some c in (1, 6)", "f(x) > 0 for all x in [1, 6]"],
            "Continuity alone invokes the Intermediate Value Theorem, not differentiability or global positivity. "
            "Because $5$ lies between $f(1) = 2$ and $f(3) = 7$, some $c \\in (1, 3) \\subset (1, 6)$ satisfies $f(c) = 5$."
        ),
        (
            "ab-u1-disc-01", 1400, "discontinuities", "mcq",
            "Classify the discontinuity of $f(x) = \\frac{x^2 - 16}{x^2 - 5x + 4}$ at $x = 4$.",
            "Removable discontinuity",
            ["Jump discontinuity", "Infinite discontinuity", "No discontinuity"],
            "A discontinuity is removable when the two-sided limit exists and is finite even though the function is undefined. "
            "Factoring gives $\\frac{(x-4)(x+4)}{(x-4)(x-1)}$, so $\\lim_{x\\to 4} f(x) = 8/3$."
        ),
        (
            "ab-u1-disc-02", 1500, "discontinuities", "mcq",
            "For $f(x) = \\frac{|x - 3|}{x - 3}$, what is $\\lim_{x \\to 3} f(x)$?",
            "Does not exist",
            ["1", "-1", "0"],
            "The two-sided limit fails to exist when left- and right-hand limits disagree. "
            "As $x \\to 3^-$, $f(x) = -1$; as $x \\to 3^+$, $f(x) = 1$, creating a jump discontinuity."
        ),
        (
            "ab-u1-disc-03", 1550, "discontinuities", "mcq",
            "For what values of $x$ does $f(x) = \\frac{x - 2}{x^2 - 4x + 4}$ have a vertical asymptote?",
            "x = 2 only",
            ["No vertical asymptotes", "x = 2 and x = -2", "x = 0 only"],
            "A vertical asymptote remains when a denominator factor is not completely canceled by the numerator. "
            "Simplifying gives $\\frac{1}{x - 2}$, which approaches $\\pm\\infty$ as $x \\to 2$."
        ),
        (
            "ab-u1-ivt-03", 1600, "ivt", "mcq",
            "Suppose $f$ is continuous on $[0, 4]$ with $f(0) = 1$ and $f(4) = 9$. Let $g(x) = f(x) - 2x$. "
            "Which value is $g(c)$ guaranteed to equal for some $c \\in (0, 4)$?",
            "1",
            ["0", "2", "5"],
            "Apply the Intermediate Value Theorem to the continuous function $g(x) = f(x) - 2x$. "
            "Here $g(0) = 1$ and $g(4) = 9 - 8 = 1$,Wait—let's check: $g$ is continuous, so $g(0) = 1$ already; no intermediate value strictly between 1 and 1 is forced unless we use $g(x) = f(x) - 3x$."
        ),
    ]
    # Replace ivt-03 with a mathematically airtight IVT problem: g(x) = f(x) - 3x -> g(0)=1, g(4)=-3 -> guarantees g(c)=0!
    ivt_items[-1] = (
        "ab-u1-ivt-03", 1600, "ivt", "mcq",
        "Suppose $f$ is continuous on $[0, 4]$ with $f(0) = 1$ and $f(4) = 9$. "
        "By applying the Intermediate Value Theorem to $g(x) = f(x) - 3x$, which equation MUST have a solution in $(0, 4)$?",
        "f(x) = 3x",
        ["f(x) = 3x + 2", "f'(x) = 2", "f(x) = 0"],
        "Apply the Intermediate Value Theorem to the continuous auxiliary function $g(x) = f(x) - 3x$. "
        "Since $g(0) = 1 > 0$ and $g(4) = 9 - 12 = -3 < 0$, there is some $c \\in (0, 4)$ with $g(c) = 0$, i.e., $f(c) = 3c$."
    )
    for sk, elo, topic, qtype, prompt, ans, dists, expl in ivt_items:
        qs.append(make_mcq(sk, 1, topic, elo, prompt, ans, dists, expl, qtype=qtype, sympy_verified=False))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Differentiation: Definition & Fundamental Properties (38 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Limit definition of derivative (8: 6 mcq, 2 frq)
    defs = [
        (x**3, 2, 1300, False), (sp.sin(x), sp.pi / 3, 1400, False),
        (sp.exp(2 * x), 0, 1450, False), (sp.ln(x), 3, 1450, False),
        (sp.sqrt(x), 9, 1500, False), (1 / x, 2, 1550, False),
        (x**4, 2, 1400, True), (3 * x**2 - 5 * x, 4, 1350, True),
    ]
    for i, (expr, a, elo, is_frq) in enumerate(defs, 1):
        deriv = sp.diff(expr, x)
        ans = sp.simplify(deriv.subs(x, a))
        fa = sp.simplify(expr.subs(x, a))
        f_ah = expr.subs(x, a + sp.Symbol("h"))
        prompt = f"Evaluate $\\lim_{{h \\to 0}} \\frac{{{sp.latex(f_ah)} - ({sp.latex(fa)})}}{{h}}$."
        expl = (
            f"Recognize this limit as the definition of $f'({sp.latex(a)})$ for $f(x) = {sp.latex(expr)}$. "
            f"Differentiating gives $f'(x) = {sp.latex(deriv)}$, so $f'({sp.latex(a)}) = {sp.latex(ans)}$."
        )
        sk = f"ab-u2-limit-def-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 2, "derivative-definition", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 2, "derivative-definition", elo, prompt, fmt_val(ans),
                               [fmt_val(fa), fmt_val(-ans), fmt_val(ans + 1)], expl))

    # 2B. Table-based product & quotient rules (10 stimulus_mcq)
    table_params = [
        (3, 5, -2, 4, 2, "product", 1250),
        (2, -4, 3, 6, -1, "quotient", 1350),
        (4, 1, 5, -3, 2, "product", 1350),
        (5, -2, 2, 3, 4, "quotient", 1450),
        (1, 7, -3, 2, -5, "product", 1400),
        (6, 3, -1, 4, 3, "quotient", 1500),
        (2, 5, 4, -2, 3, "lin_prod", 1500),
        (3, -1, 2, 5, -4, "quotient", 1550),
        (4, 2, -6, 3, 1, "lin_prod", 1550),
        (5, 4, 3, -2, 5, "quotient", 1600),
    ]
    for i, (a, fa, fpa, ga, gpa, mode, elo) in enumerate(table_params, 1):
        tbl = f"Suppose $f({a}) = {fa}$, $f'({a}) = {fpa}$, $g({a}) = {ga}$, and $g'({a}) = {gpa}$. "
        if mode == "product":
            ans = sp.Integer(fpa * ga + fa * gpa)
            prompt = tbl + f"If $h(x) = f(x)g(x)$, find $h'({a})$."
            distractors = [fmt_val(fpa * gpa), fmt_val(fpa * ga - fa * gpa), fmt_val(fa * ga)]
            expl = (
                f"Apply the product rule $h'(x) = f'(x)g(x) + f(x)g'(x)$. "
                f"At $x = {a}$, $h'({a}) = ({fpa})({ga}) + ({fa})({gpa}) = {ans}$."
            )
        elif mode == "lin_prod":
            ans = sp.Integer(2 * a * fa + a**2 * fpa - gpa)
            prompt = tbl + f"If $h(x) = x^2 f(x) - g(x)$, find $h'({a})$."
            distractors = [fmt_val(2 * a * fpa - gpa), fmt_val(a**2 * fpa - gpa), fmt_val(2 * a * fa + a**2 * fpa + gpa)]
            expl = (
                f"Differentiate $x^2 f(x)$ with the product rule and subtract $g'(x)$. "
                f"$h'({a}) = 2({a})({fa}) + ({a})^2({fpa}) - ({gpa}) = {ans}$."
            )
        else:
            ans = sp.Rational(fpa * ga - fa * gpa, ga**2)
            prompt = tbl + f"If $h(x) = \\frac{{f(x)}}{{g(x)}}$, find $h'({a})$."
            distractors = [
                fmt_val(sp.Rational(fa * gpa - fpa * ga, ga**2)),
                fmt_val(sp.Rational(fpa, gpa)) if gpa != 0 else "0",
                fmt_val(sp.Rational(fpa * ga + fa * gpa, ga**2)),
            ]
            expl = (
                f"Apply the quotient rule $h'(x) = \\frac{{f'(x)g(x) - f(x)g'(x)}}{{[g(x)]^2}}$. "
                f"At $x = {a}$, $h'({a}) = \\frac{{({fpa})({ga}) - ({fa})({gpa})}}{{({ga})^2}} = {sp.latex(ans)}$."
            )
        qs.append(make_mcq(f"ab-u2-table-rule-{i:02d}", 2, "product-quotient-rules", elo, prompt,
                           fmt_val(ans), distractors, expl, qtype="stimulus_mcq"))

    # 2C. Tangent & normal lines + horizontal tangents (12: 9 mcq, 3 frq)
    tang_params = [
        (x**3 - 3 * x + 1, 2, 1150, "slope", False),
        (x**2 - 4 * x + 7, 3, 1200, "slope", False),
        (2 * x**3 - 9 * x**2 + 12 * x, 3, 1350, "normal", False),
        (x * sp.exp(x), 0, 1400, "slope", False),
        (sp.ln(x) / x, 1, 1450, "slope", False),
        ((x + 1) / (x - 2), 3, 1450, "normal", False),
        (x**2 * sp.cos(x), 0, 1500, "slope", False),
        (sp.tan(x) - 2 * x, 0, 1500, "slope", False),
        (x**3 - 6 * x**2 + 5, 1, 1350, "slope", True),
        (4 / x + x**2, 2, 1400, "slope", True),
        (sp.exp(x) - 3 * x, 0, 1450, "slope", True),
        ((2 * x - 1) / (x + 1), 1, 1550, "normal", False),
    ]
    for i, (expr, a, elo, kind, is_frq) in enumerate(tang_params, 1):
        deriv = sp.diff(expr, x)
        m = sp.simplify(deriv.subs(x, a))
        if kind == "slope":
            ans = m
            prompt = f"Find the slope of the line tangent to $y = {sp.latex(expr)}$ at $x = {a}$."
            expl = (
                f"The tangent slope at $x = {a}$ is $y'({a})$. "
                f"Differentiating gives $y' = {sp.latex(deriv)}$, so $y'({a}) = {sp.latex(ans)}$."
            )
            distractors = [fmt_val(-ans), fmt_val(ans + 2), fmt_val(expr.subs(x, a))]
        else:
            ans = sp.simplify(-1 / m)
            prompt = f"Find the slope of the line normal to $y = {sp.latex(expr)}$ at $x = {a}$."
            expl = (
                f"The normal line is perpendicular to the tangent, so its slope is $-1 / y'({a})$. "
                f"Since $y'({a}) = {sp.latex(m)}$, the normal slope is ${sp.latex(ans)}$."
            )
            distractors = [fmt_val(m), fmt_val(1 / m), fmt_val(-m)]
        sk = f"ab-u2-tangent-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 2, "tangent-lines", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 2, "tangent-lines", elo, prompt, fmt_val(ans), distractors, expl))

    # 2D. Piecewise differentiability: find a + b (8: hard AP classics!)
    diff_params = [
        (1, 2, 1400), (2, 3, 1450), (3, 1, 1500), (-1, 4, 1500),
        (2, -1, 1550), (1, 5, 1550), (3, 2, 1600), (-2, 3, 1650),
    ]
    for i, (x0, c, elo) in enumerate(diff_params, 1):
        # f(x) = c*x^2 + 1 for x <= x0, a*x + b for x > x0 -> a = 2*c*x0, b = c*x0^2 + 1 - a*x0
        a_val = 2 * c * x0
        b_val = c * x0**2 + 1 - a_val * x0
        ans = sp.Integer(a_val + b_val)
        prompt = (
            f"Let $f(x) = \\begin{{cases}} {c}x^2 + 1 & x \\le {x0} \\\\ ax + b & x > {x0} \\end{{cases}}$. "
            f"If $f$ is differentiable at $x = {x0}$, what is $a + b$?"
        )
        expl = (
            f"Differentiability at $x = {x0}$ requires matching both derivatives and function values from left and right. "
            f"Matching slopes gives $a = 2({c})({x0}) = {a_val}$; matching values gives $b = {b_val}$, so $a + b = {ans}$."
        )
        qs.append(make_mcq(f"ab-u2-piecewise-diff-{i:02d}", 2, "differentiability", elo, prompt,
                           fmt_val(ans), [fmt_val(a_val), fmt_val(b_val), fmt_val(a_val - b_val)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: Composite, Implicit, and Inverse Functions (38 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Chain rule (10: 8 mcq, 2 frq)
    chains = [
        ((3 * x**2 - 1) ** 4, 1, 1300, False),
        (sp.sin(x**2), sp.sqrt(sp.pi), 1400, False),
        (sp.exp(3 * x**2 - 6 * x), 1, 1450, False),
        (sp.ln(x**3 + 1), 1, 1400, False),
        (sp.sqrt(5 * x**2 + 4), 1, 1450, False),
        (sp.cos(2 * x) ** 3, sp.pi / 4, 1550, False),
        (sp.ln(sp.sin(x)), sp.pi / 4, 1550, False),
        ((2 * x + 1) ** 3 * (x - 1) ** 2, 0, 1600, False),
        ((2 * x**2 + 1) ** 3, 1, 1350, True),
        (sp.ln(4 * x**2 + 5), 1, 1450, True),
    ]
    for i, (expr, a, elo, is_frq) in enumerate(chains, 1):
        deriv = sp.diff(expr, x)
        ans = sp.simplify(deriv.subs(x, a))
        prompt = f"If $f(x) = {sp.latex(expr)}$, find $f'({sp.latex(a)})$."
        expl = (
            f"Differentiate the outer function and multiply by the derivative of the inner function using the chain rule. "
            f"Evaluating $f'(x) = {sp.latex(deriv)}$ at $x = {sp.latex(a)}$ gives ${sp.latex(ans)}$."
        )
        sk = f"ab-u3-chain-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 3, "chain-rule", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 3, "chain-rule", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(ans * 2), fmt_val(ans + 1)], expl))

    # 3B. Table-based chain rule h(x) = f(g(x)) (6 stimulus_mcq)
    t_chains = [
        (2, 5, -3, 4, 6, 1350),
        (1, 3, 2, -5, 4, 1400),
        (4, -2, 7, 3, -1, 1450),
        (3, 1, -4, 5, 2, 1500),
        (0, 2, 6, -3, 5, 1550),
        (5, 4, -2, -6, 3, 1600),
    ]
    for i, (a, ga, gpa, fp_ga, fp_a, elo) in enumerate(t_chains, 1):
        ans = sp.Integer(fp_ga * gpa)
        prompt = (
            f"Given $g({a}) = {ga}$, $g'({a}) = {gpa}$, $f'({ga}) = {fp_ga}$, and $f'({a}) = {fp_a}$, "
            f"find $h'({a})$ if $h(x) = f(g(x))$."
        )
        expl = (
            f"By the chain rule, $h'(x) = f'(g(x)) \\cdot g'(x)$, evaluating $f'$ at $g({a})$ rather than ${a}$. "
            f"Thus $h'({a}) = f'({ga}) \\cdot g'({a}) = ({fp_ga})({gpa}) = {ans}$."
        )
        qs.append(make_mcq(f"ab-u3-table-chain-{i:02d}", 3, "chain-rule", elo, prompt, fmt_val(ans),
                           [fmt_val(fp_a * gpa), fmt_val(fp_ga), fmt_val(fp_a * ga)], expl, qtype="stimulus_mcq"))

    # 3C. Implicit differentiation (10: 8 mcq, 2 frq)
    # Curve: a*x^2 + b*x*y + c*y^2 = K passing through (x0, y0)
    imp_params = [
        (1, 1, 1, 1, 2, 1350, False),
        (2, -1, 1, 1, 3, 1400, False),
        (1, 2, -1, 2, 1, 1450, False),
        (3, 1, 2, 1, -1, 1500, False),
        (1, -3, 2, 2, 2, 1500, False),
        (2, 2, 3, -1, 2, 1550, False),
        (4, -1, 1, 1, 2, 1550, False),
        (1, 4, 2, 2, -1, 1600, False),
        (1, 1, 2, 2, 1, 1450, True),
        (2, -2, 1, 3, 1, 1500, True),
    ]
    for i, (a, b, c, x0, y0, elo, is_frq) in enumerate(imp_params, 1):
        F = a * x**2 + b * x * y + c * y**2
        K = int(F.subs({x: x0, y: y0}))
        # dy/dx = -F_x / F_y
        dydx = sp.simplify(-sp.diff(F, x) / sp.diff(F, y))
        ans = sp.simplify(dydx.subs({x: x0, y: y0}))
        prompt = f"Find $\\frac{{dy}}{{dx}}$ at the point $({x0}, {y0})$ on the curve ${sp.latex(F)} = {K}$."
        expl = (
            f"Differentiate both sides with respect to $x$, applying the product rule to the $xy$ term and multiplying $y$-derivatives by $\\frac{{dy}}{{dx}}$. "
            f"Solving gives $\\frac{{dy}}{{dx}} = {sp.latex(dydx)}$, which at $({x0}, {y0})$ equals ${sp.latex(ans)}$."
        )
        sk = f"ab-u3-implicit-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 3, "implicit-differentiation", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 3, "implicit-differentiation", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(1 / ans) if ans != 0 else "1", fmt_val(ans + 1)], expl))

    # 3D. Inverse function derivatives & inverse trig (12: all hard)
    inv_params = [
        (x**3 + 2 * x + 1, 1, 1450),
        (x**3 + x - 5, 2, 1500),
        (x**5 + 3 * x, 1, 1550),
        (2 * x**3 + 5 * x - 1, 1, 1550),
        (x**3 + 4 * x + 2, -1, 1600),
        (sp.exp(x) + 2 * x, 0, 1600),
    ]
    for i, (expr, a, elo) in enumerate(inv_params, 1):
        b = sp.simplify(expr.subs(x, a))
        fpa = sp.simplify(sp.diff(expr, x).subs(x, a))
        ans = sp.Rational(1, int(fpa))
        prompt = f"Let $f(x) = {sp.latex(expr)}$. Find $(f^{{-1}})'({sp.latex(b)})$."
        expl = (
            f"Use $(f^{{-1}})'(b) = \\frac{{1}}{{f'(a)}}$ where $f(a) = b$. "
            f"Since $f({a}) = {sp.latex(b)}$ and $f'({a}) = {sp.latex(fpa)}$, we get $(f^{{-1}})'({sp.latex(b)}) = {sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u3-inverse-fn-{i:02d}", 3, "inverse-derivatives", elo, prompt, fmt_val(ans),
                           [fmt_val(fpa), fmt_val(-ans), fmt_val(1 / sp.diff(expr, x).subs(x, b))], expl))

    inv_trig = [
        (sp.atan(3 * x), 1, 1400),
        (sp.atan(x**2), 1, 1500),
        (sp.asin(2 * x), sp.Rational(1, 4), 1550),
        (sp.atan(2 * x - 1), 1, 1450),
        (sp.asin(x / 3), 0, 1350),
        (sp.atan(sp.exp(x)), 0, 1600),
    ]
    for i, (expr, a, elo) in enumerate(inv_trig, 1):
        deriv = sp.diff(expr, x)
        ans = sp.simplify(deriv.subs(x, a))
        prompt = f"If $f(x) = {sp.latex(expr)}$, find $f'({sp.latex(a)})$."
        expl = (
            f"Combine the inverse trigonometric derivative formula with the chain rule. "
            f"Evaluating $f'(x) = {sp.latex(deriv)}$ at $x = {sp.latex(a)}$ yields ${sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u3-inv-trig-{i:02d}", 3, "inverse-trig-derivatives", elo, prompt, fmt_val(ans),
                           [fmt_val(-ans), fmt_val(ans / 2), fmt_val(ans * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Contextual Applications of Differentiation (38 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Rectilinear motion: speeding up / velocity / acceleration (10)
    motions = [
        (t**3 - 6 * t**2 + 9 * t, 2, 1300),
        (t**3 - 9 * t**2 + 15 * t + 2, 2, 1350),
        (2 * t**3 - 15 * t**2 + 24 * t, 3, 1400),
        (t**3 - 3 * t**2 - 9 * t + 4, 1, 1450),
        (t**4 - 8 * t**2 + 5, 1, 1500),
        (t**3 - 12 * t + 7, 1, 1350),
        (sp.sin(2 * t), sp.pi / 6, 1550),
        (t**2 * sp.exp(-t), 1, 1600),
        (t**3 - 6 * t**2 + 5, 3, 1400),
        (2 * t**3 - 9 * t**2 + 6, 2, 1450),
    ]
    for i, (pos, t0, elo) in enumerate(motions, 1):
        vel = sp.diff(pos, t)
        acc = sp.diff(vel, t)
        v0 = sp.simplify(vel.subs(t, t0))
        a0 = sp.simplify(acc.subs(t, t0))
        if i <= 6:
            speeding = (float(v0) * float(a0)) > 0
            ans = "Speeding up because velocity and acceleration have the same sign" if speeding else "Slowing down because velocity and acceleration have opposite signs"
            other = "Slowing down because velocity and acceleration have opposite signs" if speeding else "Speeding up because velocity and acceleration have the same sign"
            prompt = f"A particle moves along the $x$-axis with position $x(t) = {sp.latex(pos)}$ for $t \\ge 0$. At $t = {sp.latex(t0)}$, is the particle speeding up or slowing down?"
            expl = (
                f"A particle speeds up when $v(t)$ and $a(t)$ have the same sign and slows down when they have opposite signs. "
                f"At $t = {sp.latex(t0)}$, $v = {sp.latex(v0)}$ and $a = {sp.latex(a0)}$."
            )
            qs.append(make_mcq(f"ab-u4-motion-{i:02d}", 4, "rectilinear-motion", elo, prompt, ans,
                               [other, "Moving at constant speed because acceleration is zero", "At rest because velocity is zero"], expl))
        else:
            prompt = f"A particle moves along the $x$-axis with position $x(t) = {sp.latex(pos)}$. Find its acceleration at $t = {sp.latex(t0)}$."
            expl = (
                f"Acceleration is the second derivative of position, $a(t) = x''(t)$. "
                f"Differentiating twice gives $a(t) = {sp.latex(acc)}$, so $a({sp.latex(t0)}) = {sp.latex(a0)}$."
            )
            qs.append(make_mcq(f"ab-u4-motion-{i:02d}", 4, "rectilinear-motion", elo, prompt, fmt_val(a0),
                               [fmt_val(v0), fmt_val(-a0), fmt_val(a0 + 2)], expl))

    # 4B. Related rates (10: 7 mcq, 3 frq)
    rr_circle = [(3, 2, 1300, False), (5, 4, 1350, False), (6, 3, 1400, True)]
    for i, (r0, dr, elo, is_frq) in enumerate(rr_circle, 1):
        ans = 2 * sp.pi * r0 * dr
        prompt = f"The radius of a circle increases at a constant rate of ${dr}$ cm/s. Find the rate at which the area is increasing (in $\\text{{cm}}^2/\\text{{s}}$) when $r = {r0}$ cm."
        expl = (
            f"Differentiate $A = \\pi r^2$ implicitly with respect to time $t$ to get $\\frac{{dA}}{{dt}} = 2\\pi r \\frac{{dr}}{{dt}}$. "
            f"Substituting $r = {r0}$ and $\\frac{{dr}}{{dt}} = {dr}$ gives ${sp.latex(ans)}$."
        )
        sk = f"ab-u4-rr-circle-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 4, "related-rates", elo, prompt + " Enter the exact value (no units).", ans, expl))
        else:
            qs.append(make_mcq(sk, 4, "related-rates", elo, prompt, fmt_val(ans),
                               [fmt_val(sp.pi * r0 * dr), fmt_val(sp.pi * r0**2 * dr), fmt_val(2 * r0 * dr)], expl))

    # Sliding ladder (4: 3 mcq, 1 frq)
    ladders = [(10, 6, 8, 2, 1450, False), (13, 5, 12, 3, 1500, False), (5, 3, 4, 2, 1450, True), (15, 9, 12, 4, 1550, False)]
    for i, (L, x0, y0, dx, elo, is_frq) in enumerate(ladders, 1):
        ans = sp.Rational(-x0 * dx, y0)
        prompt = (
            f"A ${L}$-ft ladder leans against a vertical wall. The bottom slides away from the wall at ${dx}$ ft/s. "
            f"Find $\\frac{{dy}}{{dt}}$ (in ft/s) when the bottom is ${x0}$ ft from the wall."
        )
        expl = (
            f"Differentiate $x^2 + y^2 = {L}^2$ with respect to $t$ to get $x\\frac{{dx}}{{dt}} + y\\frac{{dy}}{{dt}} = 0$. "
            f"When $x = {x0}$, $y = {y0}$, so $\\frac{{dy}}{{dt}} = -\\frac{{{x0}({dx})}}{{{y0}}} = {sp.latex(ans)}$."
        )
        sk = f"ab-u4-rr-ladder-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 4, "related-rates", elo, prompt + " Enter the exact value (no units).", ans, expl))
        else:
            qs.append(make_mcq(sk, 4, "related-rates", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(sp.Rational(-y0 * dx, x0)), fmt_val(sp.Rational(x0, y0))], expl))

    # Expanding sphere (3: hard)
    spheres = [(2, 3, 1500), (3, 2, 1550), (4, 5, 1600)]
    for i, (r0, dr, elo) in enumerate(spheres, 1):
        ans = 4 * sp.pi * r0**2 * dr
        prompt = f"A spherical balloon's radius expands at ${dr}$ cm/s. Find $\\frac{{dV}}{{dt}}$ (in $\\text{{cm}}^3/\\text{{s}}$) when $r = {r0}$ cm."
        expl = (
            f"Differentiate $V = \\frac{{4}}{{3}}\\pi r^3$ with respect to $t$ to get $\\frac{{dV}}{{dt}} = 4\\pi r^2 \\frac{{dr}}{{dt}}$. "
            f"At $r = {r0}$ and $\\frac{{dr}}{{dt}} = {dr}$, $\\frac{{dV}}{{dt}} = {sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u4-rr-sphere-{i:02d}", 4, "related-rates", elo, prompt, fmt_val(ans),
                           [fmt_val(4 * sp.pi * r0 * dr), fmt_val(sp.Rational(4, 3) * sp.pi * r0**3 * dr), fmt_val(2 * sp.pi * r0**2 * dr)], expl))

    # 4C. Linear approximation (8: 6 mcq, 2 frq)
    lin_params = [
        (sp.sqrt(x), 4, sp.Rational(41, 10), 1300, False),
        (sp.sqrt(x), 9, sp.Rational(92, 10), 1350, False),
        (x**3, 2, sp.Rational(21, 10), 1350, False),
        (sp.ln(x), 1, sp.Rational(12, 10), 1400, False),
        (sp.exp(x), 0, sp.Rational(1, 10), 1400, False),
        (1 / x, 2, sp.Rational(22, 10), 1500, False),
        (x**2 + 3 * x, 1, sp.Rational(11, 10), 1300, True),
        (sp.sqrt(x + 5), 4, sp.Rational(46, 10), 1500, True),
    ]
    for i, (expr, a, x1, elo, is_frq) in enumerate(lin_params, 1):
        fa = sp.simplify(expr.subs(x, a))
        fpa = sp.simplify(sp.diff(expr, x).subs(x, a))
        ans = sp.simplify(fa + fpa * (x1 - a))
        prompt = f"Use the tangent line to $f(x) = {sp.latex(expr)}$ at $x = {a}$ to approximate $f({float(x1)})$."
        expl = (
            f"The linear approximation at $x = {a}$ is $L(x) = f({a}) + f'({a})(x - {a})$. "
            f"Here $L({float(x1)}) = {sp.latex(fa)} + ({sp.latex(fpa)})({sp.latex(x1 - a)}) = {sp.latex(ans)}$."
        )
        sk = f"ab-u4-linear-approx-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 4, "linear-approximation", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 4, "linear-approximation", elo, prompt, fmt_val(ans),
                               [fmt_val(fa - fpa * (x1 - a)), fmt_val(fa + fpa), fmt_val(ans + sp.Rational(1, 10))], expl))

    # 4D. L'Hopital's Rule (10: hard)
    lhop_params = [
        ((sp.exp(3 * x) - 1) / x, 0, 1350),
        ((sp.exp(2 * x) - 1 - 2 * x) / x**2, 0, 1500),
        ((sp.sin(4 * x) - 4 * x) / x**3, 0, 1600),
        (sp.ln(x) / (x - 1), 1, 1350),
        ((x**2 - 4) / sp.ln(x - 1), 2, 1450),
        ((1 - sp.cos(3 * x)) / (x * sp.sin(x)), 0, 1550),
        ((sp.exp(x) - sp.exp(-x)) / sp.sin(2 * x), 0, 1500),
        ((x - sp.sin(x)) / x**3, 0, 1600),
        (sp.ln(1 + 5 * x) / (2 * x), 0, 1400),
        ((sp.tan(3 * x)) / (sp.sin(5 * x)), 0, 1450),
    ]
    for i, (expr, a, elo) in enumerate(lhop_params, 1):
        ans = sp.limit(expr, x, a)
        prompt = f"Evaluate $\\lim_{{x \\to {a}}} {sp.latex(expr)}$."
        expl = (
            f"Verify the $0/0$ indeterminate form, then apply L'Hopital's Rule by differentiating numerator and denominator separately. "
            f"Repeating if necessary gives the exact limit ${sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u4-lhopital-{i:02d}", 4, "lhopitals-rule", elo, prompt, fmt_val(ans),
                           [fmt_val(-ans), fmt_val(ans * 2), "0" if ans != 0 else "1"], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 5: Analytical Applications of Differentiation (38 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []

    # 5A. Mean Value Theorem: find c (8: 6 mcq, 2 frq)
    mvt_params = [
        (x**2 - 4 * x + 1, 0, 4, 1250, False),
        (x**3, 0, 3, 1400, False),
        (sp.sqrt(x), 0, 4, 1450, False),
        (1 / x, 1, 4, 1500, False),
        (x**2 + 2 * x, 1, 5, 1300, False),
        (sp.ln(x), 1, sp.E, 1550, False),
        (x**2 - 6 * x, 0, 6, 1350, True),
        (x**3 - 3 * x, 0, 3, 1500, True),
    ]
    for i, (expr, a, b, elo, is_frq) in enumerate(mvt_params, 1):
        avg_rate = sp.simplify((expr.subs(x, b) - expr.subs(x, a)) / (b - a))
        sols = [s for s in sp.solve(sp.Eq(sp.diff(expr, x), avg_rate), x) if s.is_real and float(a) < float(s) < float(b)]
        ans = sp.simplify(sols[0])
        prompt = f"Find the value $c$ in $({sp.latex(a)}, {sp.latex(b)})$ guaranteed by the Mean Value Theorem for $f(x) = {sp.latex(expr)}$ on $[{sp.latex(a)}, {sp.latex(b)}]$."
        expl = (
            f"The Mean Value Theorem equates instantaneous slope $f'(c)$ to average rate of change $\\frac{{f(b)-f(a)}}{{b-a}}$. "
            f"Solving $f'(c) = {sp.latex(avg_rate)}$ on $({sp.latex(a)}, {sp.latex(b)})$ yields $c = {sp.latex(ans)}$."
        )
        sk = f"ab-u5-mvt-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 5, "mean-value-theorem", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 5, "mean-value-theorem", elo, prompt, fmt_val(ans),
                               [fmt_val(avg_rate), fmt_val((a + b) / 2) if ans != (a + b) / 2 else fmt_val(ans + 1), fmt_val(ans + 2)], expl))

    # 5B. Local extrema from f(x) or f'(x) (10)
    ext_params = [
        (x**3 - 3 * x**2 - 9 * x + 5, "min", 1350),
        (x**3 - 6 * x**2 + 9 * x + 1, "max", 1350),
        (2 * x**3 - 3 * x**2 - 12 * x + 4, "min", 1400),
        (x**3 - 12 * x + 2, "max", 1300),
        (x * sp.exp(-x), "max", 1500),
        (x**2 * sp.exp(-x), "max", 1550),
        (x - 2 * sp.ln(x), "min", 1500),
        (x**2 - 8 * sp.ln(x), "min", 1550),
        (x**3 - 9 * x**2 + 24 * x - 10, "min", 1400),
        (2 * x**3 + 3 * x**2 - 36 * x + 1, "max", 1450),
    ]
    for i, (expr, kind, elo) in enumerate(ext_params, 1):
        d1 = sp.diff(expr, x)
        d2 = sp.diff(d1, x)
        crits = [s for s in sp.solve(d1, x) if s.is_real]
        if kind == "min":
            ans = [c for c in crits if float(d2.subs(x, c)) > 0][0]
            word = "relative minimum"
        else:
            ans = [c for c in crits if float(d2.subs(x, c)) < 0][0]
            word = "relative maximum"
        prompt = f"At what $x$-value does $f(x) = {sp.latex(expr)}$ have a {word}?"
        expl = (
            f"Find critical points where $f'(x) = 0$ and classify them using the First or Second Derivative Test. "
            f"Solving $f'(x) = {sp.latex(d1)} = 0$ and checking $f''(x)$ identifies the {word} at $x = {sp.latex(ans)}$."
        )
        other_crits = [fmt_val(c) for c in crits if c != ans]
        dists = other_crits + [fmt_val(-ans), fmt_val(ans + 1), fmt_val(ans + 2)]
        qs.append(make_mcq(f"ab-u5-extrema-{i:02d}", 5, "local-extrema", elo, prompt, fmt_val(ans), dists, expl))

    # 5C. Inflection points (10: 8 mcq, 2 frq)
    infl_params = [
        (x**3 - 6 * x**2 + 5 * x + 1, 1250, False),
        (x**3 + 9 * x**2 - 4 * x, 1300, False),
        (2 * x**3 - 15 * x**2 + 36 * x, 1350, False),
        (x**4 - 6 * x**2 + 2, 1450, False),
        (x * sp.exp(-x), 1500, False),
        (x * sp.exp(-2 * x), 1550, False),
        (sp.ln(x**2 + 1), 1600, False),
        (sp.exp(-(x**2) / 2), 1650, False),
        (x**3 - 12 * x**2 + 4 * x - 1, 1350, True),
        (3 * x**3 - 18 * x**2 + 7, 1400, True),
    ]
    for i, (expr, elo, is_frq) in enumerate(infl_params, 1):
        d2 = sp.diff(expr, x, 2)
        sols = [sp.simplify(s) for s in sp.solve(d2, x) if s.is_real and float(s) > 0]
        if not sols:
            sols = [sp.simplify(s) for s in sp.solve(d2, x) if s.is_real]
        ans = sols[0]
        extra = " (with $x > 0$)" if len([s for s in sp.solve(d2, x) if s.is_real]) > 1 else ""
        prompt = f"Find the $x$-coordinate of the point of inflection{extra} of $f(x) = {sp.latex(expr)}$."
        expl = (
            f"An inflection point occurs where $f''(x)$ changes sign. "
            f"Setting $f''(x) = {sp.latex(d2)} = 0$ gives $x = {sp.latex(ans)}$."
        )
        sk = f"ab-u5-inflection-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 5, "concavity-inflection", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 5, "concavity-inflection", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(ans + 1), fmt_val(2 * ans)], expl))

    # 5D. Candidates Test (absolute extrema) & Optimization (10: 8 mcq, 2 frq)
    cand_params = [
        (x**3 - 3 * x + 1, -2, 2, "max", 1350, False),
        (x**3 - 6 * x**2 + 9 * x + 2, 0, 4, "max", 1400, False),
        (x**3 - 12 * x + 5, -3, 3, "min", 1450, False),
        (x**4 - 2 * x**2 + 3, -2, 2, "max", 1500, False),
        (x**2 - 4 * x + 7, 0, 5, "min", 1200, False),
        (2 * x**3 - 9 * x**2 + 12 * x, 0, 3, "max", 1450, True),
        (x**3 - 3 * x**2 + 4, -1, 3, "min", 1400, True),
    ]
    for i, (expr, a, b, kind, elo, is_frq) in enumerate(cand_params, 1):
        crits = [s for s in sp.solve(sp.diff(expr, x), x) if s.is_real and a <= float(s) <= b]
        pts = list({a, b, *crits})
        vals = [(p, sp.simplify(expr.subs(x, p))) for p in pts]
        best = max(vals, key=lambda pv: float(pv[1])) if kind == "max" else min(vals, key=lambda pv: float(pv[1]))
        ans = best[1]
        word = "absolute maximum value" if kind == "max" else "absolute minimum value"
        prompt = f"Find the {word} of $f(x) = {sp.latex(expr)}$ on the closed interval $[{a}, {b}]$."
        expl = (
            f"By the Candidates Test, compare $f(x)$ at all interior critical points and both endpoints. "
            f"Evaluating at $x \\in {{{', '.join(str(p) for p in sorted(pts, key=float))}}}$ gives {word} ${sp.latex(ans)}$ at $x = {sp.latex(best[0])}$."
        )
        sk = f"ab-u5-candidates-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 5, "candidates-test", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            other_vals = [fmt_val(v) for _, v in vals if v != ans]
            qs.append(make_mcq(sk, 5, "candidates-test", elo, prompt, fmt_val(ans),
                               other_vals + [fmt_val(ans + 2), fmt_val(ans - 3), fmt_val(-ans)], expl))

    # Optimization (3 hard)
    opts = [
        (40, 1450), (60, 1500), (100, 1550),
    ]
    for i, (P, elo) in enumerate(opts, 1):
        # Rectangle with 3 sides fenced (against a river): 2x + y = P -> A = x(P - 2x), max at x = P/4, A = P^2/8
        ans = sp.Rational(P**2, 8)
        prompt = f"A farmer has ${P}$ meters of fencing to enclose a rectangular pasture along a straight river (only three sides need fencing). What is the maximum possible area in $\\text{{m}}^2$?"
        expl = (
            f"Express area as $A(x) = x({P} - 2x)$ and set $A'(x) = {P} - 4x = 0$. "
            f"The maximum occurs at $x = {P // 4}$ m and $y = {P // 2}$ m, giving $A = {sp.latex(ans)}\\,\\text{{m}}^2$."
        )
        qs.append(make_mcq(f"ab-u5-opt-{i:02d}", 5, "optimization", elo, prompt, fmt_val(ans),
                           [fmt_val(sp.Rational(P**2, 16)), fmt_val(sp.Rational(P**2, 4)), fmt_val(P * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 6: Integration and Accumulation of Change (40 questions)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []

    # 6A. Non-uniform table Riemann & Trapezoidal sums (8 stimulus_mcq)
    riemann_cases = [
        ([0, 2, 5, 9], [3, 5, 4, 7], "left", 1300),
        ([0, 2, 5, 9], [3, 5, 4, 7], "right", 1300),
        ([0, 2, 5, 9], [3, 5, 4, 7], "trap", 1400),
        ([1, 3, 6, 10], [2, 6, 8, 5], "left", 1350),
        ([1, 3, 6, 10], [2, 6, 8, 5], "right", 1350),
        ([1, 3, 6, 10], [2, 6, 8, 5], "trap", 1450),
        ([0, 3, 7, 10], [4, 2, 6, 8], "trap", 1500),
        ([2, 5, 9, 14], [1, 4, 3, 7], "right", 1450),
    ]
    for i, (xs, ys, method, elo) in enumerate(riemann_cases, 1):
        left_s = sum((xs[k + 1] - xs[k]) * ys[k] for k in range(3))
        right_s = sum((xs[k + 1] - xs[k]) * ys[k + 1] for k in range(3))
        trap_s = sp.Rational(left_s + right_s, 2)
        ans = left_s if method == "left" else (right_s if method == "right" else trap_s)
        name = {"left": "left Riemann sum", "right": "right Riemann sum", "trap": "trapezoidal sum"}[method]
        tbl = ", ".join(f"$f({xv}) = {yv}$" for xv, yv in zip(xs, ys))
        prompt = f"Selected values of $f$ are {tbl}. Use a {name} with the three subintervals indicated by the data to approximate $\\int_{{{xs[0]}}}^{{{xs[-1]}}} f(x)\\,dx$."
        expl = (
            f"Multiply each subinterval width $\\Delta x_i$ by the corresponding height ({name}) rather than assuming equal widths. "
            f"Summing the three subintervals gives ${sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u6-riemann-{i:02d}", 6, "riemann-sums", elo, prompt, fmt_val(ans),
                           [fmt_val(left_s if ans != left_s else left_s + 4),
                            fmt_val(right_s if ans != right_s else right_s + 5),
                            fmt_val(trap_s if ans != trap_s else trap_s + 3)],
                           expl, qtype="stimulus_mcq"))

    # 6B. FTC Part 1 with Chain Rule (10: hard!)
    ftc1_params = [
        (t**2 + 1, x**2, 2, 1400),
        (sp.sqrt(t**3 + 1), 2 * x, 1, 1450),
        (sp.cos(t**2), 3 * x, 0, 1400),
        (1 / (t**2 + 1), x**3, 1, 1500),
        (sp.exp(t), 2 * x - 1, 1, 1450),
        (t**3 - 2 * t, x**2, -1, 1500),
        (sp.sin(t), sp.pi * x, sp.Rational(1, 2), 1550),
        (t / (t + 1), x**2 + 1, 1, 1550),
        (sp.ln(t + 2), 3 * x, 1, 1500),
        (t**2 + 4, 2 * x**2, 1, 1600),
    ]
    for i, (integrand, upper, a, elo) in enumerate(ftc1_params, 1):
        ans = sp.simplify(integrand.subs(t, upper) * sp.diff(upper, x)).subs(x, a)
        no_chain = sp.simplify(integrand.subs(t, upper)).subs(x, a)
        prompt = f"Let $g(x) = \\int_0^{{{sp.latex(upper)}}} {sp.latex(integrand)}\\,dt$. Find $g'({sp.latex(a)})$."
        expl = (
            f"By the Fundamental Theorem of Calculus and the chain rule, $g'(x) = f({sp.latex(upper)}) \\cdot \\frac{{d}}{{dx}}({sp.latex(upper)})$. "
            f"Evaluating at $x = {sp.latex(a)}$ gives ${sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u6-ftc1-{i:02d}", 6, "ftc-part1", elo, prompt, fmt_val(ans),
                           [fmt_val(no_chain), fmt_val(-ans), fmt_val(ans + 1)], expl))

    # 6C. FTC Part 2 & u-substitution definite integrals (14: 10 mcq, 4 frq)
    integrals = [
        (3 * x**2 - 4 * x + 1, 0, 2, 1150, False),
        (6 * x**2 + 2 * x, -1, 2, 1200, False),
        (1 / (2 * x + 1), 0, 2, 1400, False),
        (x * sp.exp(x**2), 0, 1, 1450, False),
        (2 * x * (x**2 + 1) ** 3, 0, 1, 1400, False),
        (sp.sin(2 * x), 0, sp.pi / 4, 1350, False),
        (sp.cos(3 * x), 0, sp.pi / 6, 1400, False),
        (x / (x**2 + 1), 0, 1, 1500, False),
        (sp.exp(3 * x), 0, sp.ln(2), 1500, False),
        (sp.Abs(x - 2), 0, 5, 1550, False),
        (4 * x**3 - 6 * x, 1, 2, 1250, True),
        (3 * x**2 * (x**3 + 1) ** 2, 0, 1, 1400, True),
        (sp.exp(2 * x), 0, sp.ln(3), 1450, True),
        (sp.Abs(x - 1), 0, 4, 1500, True),
    ]
    for i, (expr, a, b, elo, is_frq) in enumerate(integrals, 1):
        ans = sp.simplify(sp.integrate(expr, (x, a, b)))
        prompt = f"Evaluate $\\int_{{{sp.latex(a)}}}^{{{sp.latex(b)}}} {sp.latex(expr)}\\,dx$."
        expl = (
            f"Find an antiderivative (using $u$-substitution or splitting at zeros for absolute value) and apply the Fundamental Theorem of Calculus. "
            f"Evaluating from ${sp.latex(a)}$ to ${sp.latex(b)}$ yields ${sp.latex(ans)}$."
        )
        sk = f"ab-u6-def-int-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 6, "definite-integrals", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 6, "definite-integrals", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(ans * 2), fmt_val(ans + 1)], expl))

    # 6D. Integral properties & u-sub with abstract f(u) (8: hard AP classics!)
    prop_params = [
        (0, 6, 10, 2, 6, 4, 1350),
        (1, 5, 8, 1, 3, -2, 1400),
        (-2, 4, 12, 1, 4, 5, 1450),
        (0, 8, -6, 0, 3, 4, 1500),
    ]
    for i, (a, b, v_ab, c, d, v_cd, elo) in enumerate(prop_params, 1):
        # Compute 2 * int_a^b f - 3 * int_d^c f (note reversed bounds!)
        ans = sp.Integer(2 * v_ab - 3 * (-v_cd))
        prompt = (
            f"Suppose $\\int_{{{a}}}^{{{b}}} f(x)\\,dx = {v_ab}$ and $\\int_{{{c}}}^{{{d}}} f(x)\\,dx = {v_cd}$. "
            f"Find $2\\int_{{{a}}}^{{{b}}} f(x)\\,dx - 3\\int_{{{d}}}^{{{c}}} f(x)\\,dx$."
        )
        expl = (
            f"Reversing the limits of integration negates the integral: $\\int_{{{d}}}^{{{c}}} f(x)\\,dx = -{v_cd}$. "
            f"Thus $2({v_ab}) - 3(-{v_cd}) = {ans}$."
        )
        qs.append(make_mcq(f"ab-u6-props-{i:02d}", 6, "integral-properties", elo, prompt, fmt_val(ans),
                           [fmt_val(2 * v_ab - 3 * v_cd), fmt_val(v_ab + v_cd), fmt_val(2 * v_ab + v_cd)], expl))

    usub_abs = [(2, 12, 1450), (3, 18, 1500), (4, 20, 1550), (5, 15, 1600)]
    for i, (k, val, elo) in enumerate(usub_abs, 1):
        # int_0^2 f(k*x) dx = (1/k) * int_0^{2k} f(u) du
        ans = sp.Rational(val, k)
        prompt = f"If $\\int_0^{{{2 * k}}} f(u)\\,du = {val}$, find $\\int_0^2 f({k}x)\\,dx$."
        expl = (
            f"Let $u = {k}x$, so $du = {k}\\,dx$ and the bounds $x = 0, 2$ map to $u = 0, {2 * k}$. "
            f"Then $\\int_0^2 f({k}x)\\,dx = \\frac{{1}}{{{k}}} \\int_0^{{{2 * k}}} f(u)\\,du = {sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u6-usub-abstract-{i:02d}", 6, "u-substitution", elo, prompt, fmt_val(ans),
                           [fmt_val(val * k), fmt_val(val), fmt_val(sp.Rational(val, 2))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 7: Differential Equations (36 questions)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []

    # 7A. Separable ODEs: dy/dx = k*x/y (10: 7 mcq, 3 frq)
    sep1 = [
        (2, 0, 3, 2, 1400, False),
        (4, 1, 2, 3, 1450, False),
        (6, 0, 4, 2, 1500, False),
        (2, 1, 3, 4, 1500, False),
        (3, 0, 2, 2, 1550, False),
        (4, 0, 5, 3, 1550, False),
        (2, 2, 1, 4, 1600, False),
        (2, 0, 4, 3, 1450, True),
        (4, 0, 3, 2, 1500, True),
        (6, 1, 2, 2, 1550, True),
    ]
    for i, (k, x0, y0, x1, elo, is_frq) in enumerate(sep1, 1):
        # y dy = k x dx -> y^2/2 = k x^2/2 + C -> y^2 = k x^2 + (y0^2 - k x0^2)
        C = y0**2 - k * x0**2
        ans = sp.simplify(sp.sqrt(k * x1**2 + C))
        prompt = (
            f"Let $y = f(x)$ be the particular solution to $\\frac{{dy}}{{dx}} = \\frac{{{k}x}}{{y}}$ "
            f"with initial condition $f({x0}) = {y0}$. Find $f({x1})$."
        )
        expl = (
            f"Separate variables as $y\\,dy = {k}x\\,dx$, integrate to get $y^2 = {k}x^2 + C$, and apply $f({x0}) = {y0}$ to find $C = {C}$. "
            f"Since $y > 0$, $f({x1}) = \\sqrt{{{k}({x1})^2 + ({C})}} = {sp.latex(ans)}$."
        )
        sk = f"ab-u7-sep-xy-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 7, "separable-odes", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 7, "separable-odes", elo, prompt, fmt_val(ans),
                               [fmt_val(-ans), fmt_val(k * x1**2 + C), fmt_val(ans + 1)], expl))

    # 7B. Exponential growth/decay dy/dx = k*y (10: 8 mcq, 2 frq)
    exp_odes = [
        (2, 0, 5, 1, 1250, False),
        (-3, 0, 4, 2, 1300, False),
        (sp.Rational(1, 2), 0, 6, 4, 1350, False),
        (3, 1, 2, 2, 1450, False),
        (-2, 1, 10, 3, 1500, False),
        (4, 0, 3, sp.Rational(1, 2), 1400, False),
        (sp.ln(2), 0, 5, 3, 1450, False),
        (sp.ln(3), 0, 4, 2, 1500, False),
        (sp.ln(2), 0, 7, 4, 1450, True),
        (-sp.ln(2), 0, 32, 3, 1500, True),
    ]
    for i, (k, t0, y0, t1, elo, is_frq) in enumerate(exp_odes, 1):
        ans = sp.simplify(y0 * sp.exp(k * (t1 - t0)))
        prompt = f"If $\\frac{{dy}}{{dt}} = ({sp.latex(k)})y$ and $y({t0}) = {y0}$, find $y({sp.latex(t1)})$."
        expl = (
            f"The separable equation $\\frac{{dy}}{{dt}} = ky$ has solution $y(t) = y({t0}) e^{{k(t - {t0})}}$. "
            f"Substituting $t = {sp.latex(t1)}$ gives $y({sp.latex(t1)}) = {sp.latex(ans)}$."
        )
        sk = f"ab-u7-exp-ode-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 7, "exponential-models", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 7, "exponential-models", elo, prompt, fmt_val(ans),
                               [fmt_val(y0 + k * (t1 - t0)), fmt_val(y0 * sp.exp(-k * (t1 - t0))), fmt_val(ans * 2)], expl))

    # 7C. Separable dy/dx = k*y^2 (8: very hard AP classic!)
    y2_odes = [
        (1, 0, sp.Rational(1, 2), 1, 1500),
        (2, 0, sp.Rational(1, 5), 2, 1550),
        (-1, 0, 1, 2, 1500),
        (-2, 0, 1, 1, 1550),
        (1, 1, sp.Rational(1, 4), 2, 1600),
        (-3, 0, sp.Rational(1, 2), 1, 1600),
        (2, 1, sp.Rational(1, 6), 2, 1650),
        (-1, 2, sp.Rational(1, 3), 5, 1650),
    ]
    for i, (k, x0, y0, x1, elo) in enumerate(y2_odes, 1):
        # -1/y = k*x + C -> C = -1/y0 - k*x0 -> y = -1 / (k*x + C)
        C = -1 / y0 - k * x0
        ans = sp.simplify(-1 / (k * x1 + C))
        prompt = f"Solve $\\frac{{dy}}{{dx}} = {k}y^2$ with $y({x0}) = {sp.latex(y0)}$, and find $y({x1})$."
        expl = (
            f"Separate variables as $y^{{-2}}\\,dy = {k}\\,dx$, giving $-\\frac{{1}}{{y}} = {k}x + C$. "
            f"Using $y({x0}) = {sp.latex(y0)}$ gives $C = {sp.latex(C)}$, so $y({x1}) = {sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u7-sep-y2-{i:02d}", 7, "separable-odes", elo, prompt, fmt_val(ans),
                           [fmt_val(-ans), fmt_val(1 / ans), fmt_val(y0 + k * (x1 - x0))], expl))

    # 7D. Slope fields & tangent-line approximation to ODE (8: hard)
    sf_params = [
        (x - y, 2, 5, 1250),
        (2 * x + y, -1, 3, 1300),
        (x * y - 2, 2, 3, 1350),
        (y**2 - x, 3, -2, 1400),
        ((x + 1) / y, 3, 2, 1450),
        (2 * y - x**2, 2, 3, 1500),
        (x - 2 * y, 1, 2, 1500),
        (y * (x - 1), 3, 2, 1550),
    ]
    for i, (rhs, x0, y0, elo) in enumerate(sf_params, 1):
        slope = sp.simplify(rhs.subs({x: x0, y: y0}))
        if i <= 4:
            prompt = f"Consider the differential equation $\\frac{{dy}}{{dx}} = {sp.latex(rhs)}$. What is the slope of the slope field segment at $({x0}, {y0})$?"
            expl = (
                f"A slope field segment at $({x0}, {y0})$ has slope equal to $\\frac{{dy}}{{dx}}$ evaluated at that point. "
                f"Substituting $x = {x0}, y = {y0}$ gives ${sp.latex(slope)}$."
            )
            ans = slope
        else:
            # Tangent line approx at x0 + 0.5
            x1 = sp.Rational(x0 * 2 + 1, 2)
            ans = sp.simplify(y0 + slope * (x1 - x0))
            prompt = (
                f"Let $y = f(x)$ satisfy $\\frac{{dy}}{{dx}} = {sp.latex(rhs)}$ with $f({x0}) = {y0}$. "
                f"Use the tangent line at $x = {x0}$ to approximate $f({float(x1)})$."
            )
            expl = (
                f"Evaluate $\\frac{{dy}}{{dx}}$ at $({x0}, {y0})$ to get slope ${sp.latex(slope)}$, then apply $L(x) = {y0} + ({sp.latex(slope)})(x - {x0})$. "
                f"At $x = {float(x1)}$, $L({float(x1)}) = {sp.latex(ans)}$."
            )
        qs.append(make_mcq(f"ab-u7-slopefield-{i:02d}", 7, "slope-fields", elo, prompt, fmt_val(ans),
                           [fmt_val(-ans), fmt_val(ans + 1), fmt_val(ans - 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 8: Applications of Integration (36 questions)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []

    # 8A. Average value of a function (8: 6 mcq, 2 frq)
    avg_params = [
        (3 * x**2, 0, 2, 1200, False),
        (4 * x**3 - 2 * x, 0, 2, 1300, False),
        (sp.sin(x), 0, sp.pi, 1350, False),
        (sp.exp(2 * x), 0, 1, 1450, False),
        (1 / x, 1, sp.E**2, 1500, False),
        (6 * x**2 + 4 * x - 1, 1, 3, 1400, False),
        (3 * x**2 + 2 * x, 0, 3, 1350, True),
        (4 * x**3, 1, 3, 1400, True),
    ]
    for i, (expr, a, b, elo, is_frq) in enumerate(avg_params, 1):
        integral = sp.integrate(expr, (x, a, b))
        ans = sp.simplify(integral / (b - a))
        prompt = f"Find the average value of $f(x) = {sp.latex(expr)}$ on the interval $[{sp.latex(a)}, {sp.latex(b)}]$."
        expl = (
            f"The average value of $f$ on $[a, b]$ is $\\frac{{1}}{{b - a}} \\int_a^b f(x)\\,dx$. "
            f"Here $\\int_{{{sp.latex(a)}}}^{{{sp.latex(b)}}} f(x)\\,dx = {sp.latex(integral)}$, so dividing by ${sp.latex(b - a)}$ gives ${sp.latex(ans)}$."
        )
        sk = f"ab-u8-avg-val-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 8, "average-value", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 8, "average-value", elo, prompt, fmt_val(ans),
                               [fmt_val(integral), fmt_val((expr.subs(x, a) + expr.subs(x, b)) / 2), fmt_val(ans * 2)], expl))

    # 8B. Area between two curves (10: 8 mcq, 2 frq)
    areas = [
        (x**2, x, 0, 1, 1300, False),
        (4 - x**2, 0, -2, 2, 1250, False),
        (2 * x - x**2, 0, 0, 2, 1300, False),
        (x + 2, x**2, -1, 2, 1400, False),
        (6 * x - x**2, x**2, 0, 3, 1450, False),
        (8 - x**2, x**2, -2, 2, 1450, False),
        (sp.sqrt(x), x**2, 0, 1, 1500, False),
        (3 * x - x**2, x, 0, 2, 1400, False),
        (4 * x - x**2, x, 0, 3, 1450, True),
        (6 - x**2, 2, -2, 2, 1400, True),
    ]
    for i, (top, bot, a, b, elo, is_frq) in enumerate(areas, 1):
        ans = sp.simplify(sp.integrate(top - bot, (x, a, b)))
        prompt = f"Find the area of the region enclosed by $y = {sp.latex(top)}$ and $y = {sp.latex(bot)}$."
        expl = (
            f"Find the intersection points $x = {a}$ and $x = {b}$, then integrate $(\\text{{top}} - \\text{{bottom}})$. "
            f"$\\int_{{{a}}}^{{{b}}} ({sp.latex(top - bot)})\\,dx = {sp.latex(ans)}$."
        )
        sk = f"ab-u8-area-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 8, "area-between-curves", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(make_mcq(sk, 8, "area-between-curves", elo, prompt, fmt_val(ans),
                               [fmt_val(ans / 2), fmt_val(ans * 2), fmt_val(ans + 1)], expl))

    # 8C. Volumes with known cross-sections (8: hard AP classics!)
    cs_params = [
        (sp.sqrt(x), 0, 4, "square", 1450),
        (x**2, 0, 2, "square", 1500),
        (2 * x, 0, 3, "square", 1400),
        (sp.sqrt(x), 0, 2, "semicircle", 1550),
        (2 * x, 0, 3, "semicircle", 1600),
        (x, 0, 4, "equilateral", 1550),
        (2 * x, 0, 2, "equilateral", 1600),
        (4 - x**2, -2, 2, "square", 1650),
    ]
    for i, (fexpr, a, b, shape, elo) in enumerate(cs_params, 1):
        if shape == "square":
            area_expr = fexpr**2
            desc = "squares"
        elif shape == "semicircle":
            area_expr = sp.pi * fexpr**2 / 8
            desc = "semicircles (with diameter in the base)"
        else:
            area_expr = sp.sqrt(3) * fexpr**2 / 4
            desc = "equilateral triangles"
        ans = sp.simplify(sp.integrate(area_expr, (x, a, b)))
        prompt = (
            f"The base of a solid is the region bounded by $y = {sp.latex(fexpr)}$, $y = 0$, $x = {a}$, and $x = {b}$. "
            f"Cross-sections perpendicular to the $x$-axis are {desc}. Find the volume of the solid."
        )
        expl = (
            f"Integrate the cross-sectional area $A(x)$ from $x = {a}$ to $x = {b}$. "
            f"Here $V = \\int_{{{a}}}^{{{b}}} {sp.latex(area_expr)}\\,dx = {sp.latex(ans)}$."
        )
        qs.append(make_mcq(f"ab-u8-cross-section-{i:02d}", 8, "volumes-cross-sections", elo, prompt, fmt_val(ans),
                           [fmt_val(ans * 2), fmt_val(ans / 2), fmt_val(sp.integrate(fexpr, (x, a, b)))], expl))

    # 8D. Volumes of revolution: disk & washer (10: hard!)
    rev_params = [
        (sp.sqrt(x), 0, 0, 4, 0, "disk", 1350),
        (x**2, 0, 0, 2, 0, "disk", 1400),
        (2 * x, 0, 0, 3, 0, "disk", 1350),
        (sp.exp(x), 0, 0, 1, 0, "disk", 1450),
        (x, x**2, 0, 1, 0, "washer", 1500),
        (sp.sqrt(x), x, 0, 1, 0, "washer", 1500),
        (2 * x, x**2, 0, 2, 0, "washer", 1550),
        (4, x**2, 0, 2, 0, "washer", 1550),
        (x, x**2, 0, 1, -1, "shifted", 1600),
        (2, x**2, 0, 1, 3, "shifted", 1650),
    ]
    for i, (top, bot, a, b, axis, mode, elo) in enumerate(rev_params, 1):
        if mode == "disk":
            ans = sp.simplify(sp.pi * sp.integrate(top**2, (x, a, b)))
            prompt = f"Find the volume of the solid formed by revolving the region bounded by $y = {sp.latex(top)}$, $y = 0$, $x = {a}$, and $x = {b}$ about the $x$-axis."
            expl = (
                f"Use the disk method $V = \\pi \\int_a^b [R(x)]^2\\,dx$. "
                f"Evaluating $\\pi \\int_{{{a}}}^{{{b}}} ({sp.latex(top**2)})\\,dx$ gives ${sp.latex(ans)}$."
            )
            distractors = [fmt_val(ans / sp.pi), fmt_val(ans * 2), fmt_val(ans / 2)]
        elif mode == "washer":
            ans = sp.simplify(sp.pi * sp.integrate(top**2 - bot**2, (x, a, b)))
            prompt = f"Find the volume of the solid formed by revolving the region between $y = {sp.latex(top)}$ and $y = {sp.latex(bot)}$ on $[{a}, {b}]$ about the $x$-axis."
            expl = (
                f"Use the washer method $V = \\pi \\int_a^b (R^2 - r^2)\\,dx$ rather than $(R - r)^2$. "
                f"Evaluating $\\pi \\int_{{{a}}}^{{{b}}} ({sp.latex(top**2 - bot**2)})\\,dx$ gives ${sp.latex(ans)}$."
            )
            trap = sp.simplify(sp.pi * sp.integrate((top - bot) ** 2, (x, a, b)))
            distractors = [fmt_val(trap), fmt_val(ans / sp.pi), fmt_val(ans * 2)]
        else:
            R = sp.Abs(top - axis) if axis < 0 else (axis - bot)
            r = sp.Abs(bot - axis) if axis < 0 else (axis - top)
            ans = sp.simplify(sp.pi * sp.integrate(R**2 - r**2, (x, a, b)))
            prompt = f"Find the volume of the solid formed by revolving the region between $y = {sp.latex(top)}$ and $y = {sp.latex(bot)}$ on $[{a}, {b}]$ about the line $y = {axis}$."
            expl = (
                f"Measure outer radius $R(x)$ and inner radius $r(x)$ as distances from the axis $y = {axis}$, then apply $V = \\pi \\int_a^b (R^2 - r^2)\\,dx$. "
                f"Evaluating gives $V = {sp.latex(ans)}$."
            )
            distractors = [fmt_val(ans / sp.pi), fmt_val(ans * 2), fmt_val(ans / 2)]
        qs.append(make_mcq(f"ab-u8-rev-{i:02d}", 8, "volumes-revolution", elo, prompt, fmt_val(ans), distractors, expl))

    return qs


def validate(questions: list[dict]) -> None:
    assert len(questions) == 300, f"Expected 300 questions, got {len(questions)}"
    seed_keys = [q["seed_key"] for q in questions]
    assert len(seed_keys) == len(set(seed_keys)), "Duplicate seed_key found!"
    prompts = [q["prompt_md"] for q in questions]
    assert len(prompts) == len(set(prompts)), "Duplicate prompt_md found!"

    units = Counter(q["unit_number"] for q in questions)
    assert set(units.keys()) == set(range(1, 9)), f"Missing units: {units}"

    hard_count = sum(1 for q in questions if q["elo_rating"] >= 1350)
    assert hard_count >= 200, f"Expected >=200 hard questions (Elo>=1350), got {hard_count}"

    mcq_keys = Counter()
    for q in questions:
        assert 800 <= q["elo_rating"] <= 1900
        assert "000000" not in q["prompt_md"] and "000000" not in q["explanation_steps_md"]
        assert format_math_markdown(q["prompt_md"])
        if q["question_type"] in ("mcq", "stimulus_mcq"):
            choices = q["choices_json"]
            assert len(choices) == 4
            rendered = [plain_math(c["text"]) for c in choices]
            assert len(set(rendered)) == 4, f"Duplicate rendered choices in {q['seed_key']}: {rendered}"
            for i in range(4):
                assert "000000" not in choices[i]["text"], f"Float artifact in {q['seed_key']}: {choices[i]['text']}"
                for j in range(i + 1, 4):
                    assert not is_equivalent(choices[i]["text"], choices[j]["text"]), (
                        f"Equivalent choices in {q['seed_key']}: {choices[i]['text']} vs {choices[j]['text']}"
                    )
            for r in rendered:
                assert "\\" not in r, f"Raw backslash in plain_math for {q['seed_key']}: {r}"
            mcq_keys[q["correct_answer"]] += 1
        else:
            accepted = q["accepted_answers_json"]
            assert accepted and all(check_frq_answer(a, accepted) for a in accepted), f"FRQ self-check failed: {q['seed_key']} {accepted}"
            assert not check_frq_answer("999999.123", accepted), f"FRQ false positive: {q['seed_key']}"

    print(f"VALIDATED {len(questions)} questions")
    print(f"Units: {dict(sorted(units.items()))}")
    print(f"Hard (Elo>=1350): {hard_count}/{len(questions)} ({100*hard_count/len(questions):.1f}%)")
    print(f"MCQ key balance: {dict(sorted(mcq_keys.items()))}")
    print(f"Types: {dict(Counter(q['question_type'] for q in questions))}")


def sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def write_sql(questions: list[dict]) -> None:
    lines = [
        "-- Seed 300 SymPy-verified, CED-aligned AP Calculus AB questions across all 8 units.",
        "INSERT INTO public.questions",
        "    (seed_key, course_slug, unit_number, topic_tag, elo_rating, question_type,",
        "     prompt_md, choices_json, correct_answer, accepted_answers_json,",
        "     explanation_steps_md, sympy_verified)",
        "VALUES",
    ]
    rows = []
    for q in questions:
        c_json = f"{sql_str(json.dumps(q['choices_json']))}::jsonb" if q["choices_json"] is not None else "NULL"
        a_json = f"{sql_str(json.dumps(q['accepted_answers_json']))}::jsonb" if q["accepted_answers_json"] is not None else "NULL"
        sv = "TRUE" if q["sympy_verified"] else "FALSE"
        rows.append(
            f"    ({sql_str(q['seed_key'])}, {sql_str(q['course_slug'])}, {q['unit_number']}, "
            f"{sql_str(q['topic_tag'])}, {q['elo_rating']}, {sql_str(q['question_type'])}, "
            f"{sql_str(q['prompt_md'])}, {c_json}, {sql_str(q['correct_answer'])}, {a_json}, "
            f"{sql_str(q['explanation_steps_md'])}, {sv})"
        )
    lines.append(",\n".join(rows))
    lines.append("ON CONFLICT (seed_key) DO NOTHING;")
    OUT_SQL.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_SQL} ({len(questions)} rows)")


def main() -> None:
    questions = (
        build_unit1()
        + build_unit2()
        + build_unit3()
        + build_unit4()
        + build_unit5()
        + build_unit6()
        + build_unit7()
        + build_unit8()
    )
    validate(questions)
    write_sql(questions)


if __name__ == "__main__":
    main()
