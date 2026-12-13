"""Generate and SymPy-verify 300 original AP Precalculus questions across all 4 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

import sympy as sp

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import fmt_val, make_frq, make_mcq, validate_batch, write_seed_sql

SLUG = "ap-precalculus"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213164000_seed_ap_precalculus_300.sql"
x, t = sp.symbols("x t", real=True)


def mcq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl)


def frq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: sp.Expr | int | float, expl: str) -> dict:
    return make_frq(SLUG, sk, u, topic, elo, prompt, ans, expl)


# ---------------------------------------------------------------------------
# Unit 1: Polynomial and Rational Functions (75 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. Average rate of change on [a, b] (20: 16 mcq, 4 frq)
    aroc_cases = [
        (x**3 - 2 * x, 1, 3, 1300, False), (2 * x**2 - 5 * x + 1, 0, 4, 1250, False),
        (x**3 + x**2, -1, 2, 1350, False), (3 * x**2 - 4 * x, 1, 5, 1350, False),
        (x**3 - 6 * x + 2, 0, 3, 1350, False), (2 * x**3 - x, 1, 2, 1400, False),
        (x**4 - 3 * x**2, 0, 2, 1450, False), (-x**3 + 4 * x, -2, 2, 1400, False),
        (x**2 + 6 * x - 3, -3, 1, 1300, False), (2 * x**3 - 3 * x**2, 1, 3, 1450, False),
        (x**3 - 4 * x**2 + 5, 0, 4, 1400, False), (4 * x**2 - 2 * x + 7, -1, 3, 1350, False),
        (x**4 - 2 * x, 1, 2, 1450, False), (3 * x**3 - 5 * x, 0, 2, 1400, False),
        (-2 * x**2 + 8 * x, 1, 4, 1350, False), (x**3 + 3 * x**2 - 2, -2, 1, 1450, False),
        (x**3 - 3 * x, 1, 4, 1400, True), (2 * x**2 + 3 * x, 0, 5, 1350, True),
        (x**3 + 2 * x**2, 0, 3, 1450, True), (x**4 - 4 * x, 0, 2, 1500, True),
    ]
    for i, (expr, a, b, elo, is_frq) in enumerate(aroc_cases, 1):
        ans = sp.simplify((expr.subs(x, b) - expr.subs(x, a)) / (b - a))
        prompt = f"Find the average rate of change of $f(x) = {sp.latex(expr)}$ on the interval $[{a}, {b}]$."
        expl = (
            f"Average rate of change on $[a, b]$ is $\\frac{{f(b) - f(a)}}{{b - a}}$. "
            f"Evaluating $\\frac{{f({b}) - f({a})}}{{{b} - ({a})}}$ gives ${sp.latex(ans)}$."
        )
        sk = f"pre-u1-aroc-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "average-rate-of-change", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 1, "average-rate-of-change", elo, prompt, fmt_val(ans),
                          [fmt_val(expr.subs(x, b) - expr.subs(x, a)), fmt_val(-ans), fmt_val(ans + 2)], expl))

    # 1B. Rational function holes (y-coordinate of removable discontinuity) (20: 16 mcq, 4 frq)
    hole_cases = [
        (2, 3, 1, 1400, False), (3, -2, 4, 1400, False), (-1, 5, 2, 1450, False),
        (4, 1, -3, 1450, False), (-2, 4, 5, 1450, False), (5, -3, 2, 1500, False),
        (1, 7, 3, 1400, False), (-3, 2, 1, 1450, False), (6, -1, 4, 1500, False),
        (2, -5, 3, 1450, False), (3, 4, -1, 1450, False), (-4, 3, 2, 1500, False),
        (5, 2, -2, 1500, False), (1, -4, 6, 1450, False), (4, 5, 2, 1500, False),
        (-2, -3, 7, 1550, False),
        (2, 4, 1, 1450, True), (3, 1, 2, 1450, True), (-1, 6, 3, 1500, True), (4, -2, 1, 1500, True),
    ]
    for i, (a, b, c, elo, is_frq) in enumerate(hole_cases, 1):
        num = sp.expand((x - a) * (x + b))
        den = sp.expand((x - a) * (x + c))
        ans = sp.Rational(a + b, a + c)
        prompt = f"The rational function $r(x) = \\frac{{{sp.latex(num)}}}{{{sp.latex(den)}}}$ has a hole at $x = {a}$. Find the $y$-coordinate of the hole."
        expl = (
            f"Cancel the common factor $(x - {a})$ to get $\\frac{{{sp.latex(x + b)}}}{{{sp.latex(x + c)}}}$, then substitute $x = {a}$. "
            f"This yields $y = \\frac{{{a + b}}}{{{a + c}}} = {sp.latex(ans)}$."
        )
        sk = f"pre-u1-hole-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "rational-functions", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 1, "rational-functions", elo, prompt, fmt_val(ans),
                          [fmt_val(sp.Rational(b, c)), fmt_val(-ans), fmt_val(a)], expl))

    # 1C. Slant asymptotes & Horizontal asymptotes (20: hard!)
    asymp_cases = [
        (2, 3, -1, 1, 1400), (1, -4, 5, 2, 1400), (3, 2, 1, -1, 1450),
        (2, -5, 4, 3, 1450), (1, 6, -2, 2, 1400), (4, -1, 3, -2, 1500),
        (3, -7, 2, 1, 1450), (2, 1, -5, -3, 1500), (5, 4, 1, 2, 1500),
        (1, -2, 7, -4, 1450), (3, 5, -4, 2, 1500), (2, -3, 6, -1, 1450),
        (4, 3, -2, 1, 1500), (1, 5, 3, -2, 1450), (3, -4, 5, 3, 1550),
        (2, 7, -1, 4, 1550), (5, -2, 3, -1, 1550), (4, -5, 2, 3, 1550),
        (1, 8, -3, 5, 1500), (6, -1, 4, 2, 1600),
    ]
    for i, (a, b, c, d, elo) in enumerate(asymp_cases, 1):
        # (a*x^2 + b*x + c) / (x - d) -> slant asymptote y = a*x + (b + a*d)
        q_poly, _ = sp.div(a * x**2 + b * x + c, x - d)
        y_int = sp.simplify(q_poly.subs(x, 0))
        prompt = f"Find the $y$-intercept of the slant (oblique) asymptote of $f(x) = \\frac{{{sp.latex(a * x**2 + b * x + c)}}}{{{sp.latex(x - d)}}}$."
        expl = (
            f"Divide the numerator by ${sp.latex(x - d)}$ using polynomial or synthetic division to obtain the linear quotient $y = {sp.latex(q_poly)}$. "
            f"Its $y$-intercept is ${sp.latex(y_int)}$."
        )
        qs.append(mcq(f"pre-u1-slant-{i:02d}", 1, "rational-asymptotes", elo, prompt, fmt_val(y_int),
                      [fmt_val(b), fmt_val(b - a * d), fmt_val(-y_int)], expl))

    # 1D. Binomial Theorem coefficients (15: hard!)
    binoms = [
        (4, 2, 1, 2, 1400), (5, 2, 1, 2, 1450), (5, 3, 2, 1, 1450), (4, 3, 2, 3, 1500),
        (6, 2, 1, 2, 1450), (5, 2, 3, 1, 1500), (4, 2, 3, 2, 1500), (6, 3, 2, 1, 1550),
        (5, 3, 1, -2, 1550), (4, 2, 2, -3, 1550), (6, 4, 1, 2, 1500), (5, 4, 2, -1, 1500),
        (4, 3, 3, -2, 1600), (6, 2, 2, -1, 1550), (5, 2, 2, -3, 1600),
    ]
    for i, (n, k, a, b, elo) in enumerate(binoms, 1):
        coeff = sp.binomial(n, k) * (a ** (n - k)) * (b**k)
        expr_str = f"({a}x + ({b}))^{n}" if b < 0 else f"({a}x + {b})^{n}"
        prompt = f"Find the coefficient of $x^{{{n - k}}}$ in the binomial expansion of ${expr_str}$."
        expl = (
            f"By the Binomial Theorem, the $x^{{{n - k}}}$ term is $\\binom{{{n}}}{{{k}}}({a}x)^{{{n - k}}}({b})^{{{k}}}$. "
            f"Evaluating gives ${sp.latex(coeff)}$."
        )
        qs.append(mcq(f"pre-u1-binom-{i:02d}", 1, "binomial-theorem", elo, prompt, fmt_val(coeff),
                      [fmt_val(sp.binomial(n, k)), fmt_val(-coeff), fmt_val(coeff * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Exponential and Logarithmic Functions (75 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Logarithmic equations log_b(a*x + c) = k (25: 20 mcq, 5 frq)
    log_eqs = [
        (2, 3, 1, 4, 1350, False), (3, 2, -1, 3, 1400, False), (2, 5, -3, 3, 1400, False),
        (4, 2, 4, 2, 1400, False), (5, 3, 1, 2, 1450, False), (2, 4, -7, 4, 1450, False),
        (3, 4, 5, 2, 1400, False), (2, 3, 5, 5, 1450, False), (5, 2, -5, 2, 1450, False),
        (3, 5, 2, 3, 1500, False), (4, 3, -5, 2, 1450, False), (2, 7, 1, 4, 1450, False),
        (6, 2, 4, 2, 1500, False), (3, 2, 7, 3, 1450, False), (2, 5, 7, 5, 1500, False),
        (4, 5, -4, 2, 1500, False), (5, 4, 9, 2, 1500, False), (2, 9, -5, 4, 1550, False),
        (3, 7, -4, 3, 1550, False), (2, 3, -11, 5, 1550, False),
        (2, 2, 4, 4, 1400, True), (3, 3, -6, 3, 1450, True), (2, 4, 8, 5, 1450, True),
        (5, 2, 5, 2, 1450, True), (4, 2, -2, 3, 1500, True),
    ]
    for i, (base, a, c, k, elo, is_frq) in enumerate(log_eqs, 1):
        ans = sp.Rational(base**k - c, a)
        prompt = f"Solve for $x$: $\\log_{{{base}}}({sp.latex(a * x + c)}) = {k}$."
        expl = (
            f"Rewrite the logarithmic equation in exponential form: ${sp.latex(a * x + c)} = {base}^{{{k}}} = {base**k}$. "
            f"Solving for $x$ gives $x = {sp.latex(ans)}$."
        )
        sk = f"pre-u2-log-eq-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 2, "logarithmic-equations", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 2, "logarithmic-equations", elo, prompt, fmt_val(ans),
                          [fmt_val(sp.Rational(base * k - c, a)), fmt_val(sp.Rational(base**k + c, a)), fmt_val(base**k)], expl))

    # 2B. Exponential modeling & half-life/doubling (25: 20 mcq, 5 frq)
    # P(t) = P0 * (base)^(t / T) evaluated at t = m * T
    exp_models = [
        (100, 2, 3, 9, 1300, False), (50, 2, 4, 12, 1350, False), (80, sp.Rational(1, 2), 5, 15, 1350, False),
        (160, sp.Rational(1, 2), 4, 16, 1400, False), (20, 3, 5, 10, 1400, False), (240, sp.Rational(1, 2), 6, 18, 1400, False),
        (15, 2, 2, 10, 1400, False), (320, sp.Rational(1, 2), 3, 15, 1450, False), (40, 3, 4, 12, 1450, False),
        (64, sp.Rational(1, 2), 7, 28, 1450, False), (25, 2, 5, 20, 1450, False), (128, sp.Rational(1, 2), 2, 12, 1450, False),
        (12, 3, 3, 9, 1450, False), (500, sp.Rational(1, 2), 10, 30, 1400, False), (30, 2, 6, 18, 1400, False),
        (400, sp.Rational(1, 2), 8, 32, 1450, False), (18, 2, 4, 16, 1450, False), (96, sp.Rational(1, 2), 5, 20, 1500, False),
        (10, 4, 3, 9, 1500, False), (729, sp.Rational(1, 3), 4, 12, 1550, False),
        (200, sp.Rational(1, 2), 5, 15, 1400, True), (40, 2, 3, 12, 1400, True),
        (120, sp.Rational(1, 2), 4, 12, 1450, True), (30, 3, 2, 6, 1450, True), (640, sp.Rational(1, 2), 6, 24, 1500, True),
    ]
    for i, (P0, base, T, t1, elo, is_frq) in enumerate(exp_models, 1):
        ans = sp.simplify(P0 * base ** sp.Rational(t1, T))
        kind = "doubles" if base == 2 else ("triples" if base == 3 else ("quadruples" if base == 4 else f"multiplies by ${sp.latex(base)}$"))
        prompt = f"A quantity starts at $P(0) = {P0}$ and {kind} every ${T}$ hours. Find $P({t1})$."
        expl = (
            f"Model the quantity as $P(t) = {P0}({sp.latex(base)})^{{t/{T}}}$. "
            f"At $t = {t1}$, the exponent is ${t1 // T}$, giving $P({t1}) = {sp.latex(ans)}$."
        )
        sk = f"pre-u2-exp-mod-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 2, "exponential-models", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 2, "exponential-models", elo, prompt, fmt_val(ans),
                          [fmt_val(P0 * base * sp.Rational(t1, T)), fmt_val(ans * base), fmt_val(ans / base)], expl))

    # 2C. Function composition & Inverses (25: hard!)
    # f(x) = (a*x + b)/(c*x + d) -> find f^{-1}(y0)
    invs = [
        (2, 3, 1, -1, 5, 1400), (3, -1, 1, 2, 2, 1450), (4, 1, 1, -2, 3, 1450),
        (2, -5, 1, 1, 1, 1450), (5, 2, 1, -3, 4, 1500), (3, 4, 2, -1, 2, 1500),
        (2, 7, 1, 2, 3, 1450), (4, -3, 1, 1, 2, 1450), (5, -1, 2, 1, 2, 1500),
        (3, 5, 1, -4, 4, 1500), (6, 1, 2, -1, 2, 1500), (2, -3, 3, 1, 1, 1550),
        (4, 5, 1, 2, 3, 1500), (5, 3, 2, -1, 3, 1550), (3, -7, 1, 2, 2, 1500),
        (7, 2, 2, -1, 3, 1550), (4, -5, 3, 1, 1, 1550), (2, 9, 1, -2, 5, 1500),
        (6, -3, 2, 1, 2, 1550), (5, 4, 3, -1, 2, 1600), (3, 8, 2, 1, 2, 1550),
        (4, 7, 3, -2, 3, 1600), (5, -6, 1, 3, 2, 1550), (2, 11, 3, -1, 3, 1600),
        (7, -4, 2, 3, 2, 1650),
    ]
    for i, (a, b, c, d, y0, elo) in enumerate(invs, 1):
        # (a*x + b)/(c*x + d) = y0 -> x = (b - d*y0) / (c*y0 - a)
        ans = sp.Rational(b - d * y0, c * y0 - a)
        prompt = f"Let $f(x) = \\frac{{{sp.latex(a * x + b)}}}{{{sp.latex(c * x + d)}}}$. Find $f^{{-1}}({y0})$."
        expl = (
            f"To find $f^{{-1}}({y0})$, solve $f(x) = {y0}$ for $x$. "
            f"Cross-multiplying ${sp.latex(a * x + b)} = {y0}({sp.latex(c * x + d)})$ gives $x = {sp.latex(ans)}$."
        )
        qs.append(mcq(f"pre-u2-inv-rat-{i:02d}", 2, "inverse-functions", elo, prompt, fmt_val(ans),
                      [fmt_val(sp.Rational(a * y0 + b, c * y0 + d)), fmt_val(-ans), fmt_val(1 / ans) if ans != 0 else "1"], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: Trigonometric and Polar Functions (75 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Sinusoidal period, amplitude, max/min (25: 20 mcq, 5 frq)
    sins = [
        (3, 2, 5, 1300, False), (4, 3, -2, 1350, False), (5, 4, 1, 1350, False),
        (6, sp.Rational(1, 2), 3, 1400, False), (2, sp.Rational(1, 3), -4, 1400, False),
        (7, 2, 4, 1350, False), (3, sp.Rational(2, 3), 2, 1450, False), (5, sp.Rational(3, 4), -1, 1450, False),
        (8, 5, 2, 1400, False), (4, sp.Rational(4, 3), 6, 1450, False), (6, 3, -5, 1400, False),
        (9, sp.Rational(1, 4), 1, 1450, False), (3, 6, -3, 1400, False), (5, sp.Rational(2, 5), 7, 1500, False),
        (7, sp.Rational(3, 2), -2, 1500, False), (4, 8, 5, 1450, False), (6, sp.Rational(5, 3), -4, 1500, False),
        (10, sp.Rational(1, 5), 3, 1500, False), (8, sp.Rational(2, 3), -6, 1550, False), (5, sp.Rational(5, 2), 4, 1550, False),
        (4, 2, 7, 1350, True), (6, 3, -1, 1400, True), (5, 4, 3, 1400, True),
        (8, 2, -3, 1450, True), (7, 5, 2, 1450, True),
    ]
    for i, (A, B, D, elo, is_frq) in enumerate(sins, 1):
        if i % 2 == 1 and not is_frq:
            ans = sp.simplify(2 * sp.pi / B)
            ask = "period"
            expl = (
                f"For $f(x) = A\\cos(Bx) + D$, the period is $\\frac{{2\\pi}}{{|B|}}$. "
                f"With $B = {sp.latex(B)}$, the period is ${sp.latex(ans)}$."
            )
            dists = [fmt_val(sp.pi / B), fmt_val(2 * sp.pi * B), fmt_val(B)]
        else:
            ans = sp.Integer(abs(A) + D)
            ask = "maximum value"
            expl = (
                f"The maximum value of $A\\cos(Bx) + D$ is $|A| + D$. "
                f"Substituting gives $|{A}| + ({D}) = {ans}$."
            )
            dists = [fmt_val(D - abs(A)), fmt_val(abs(A)), fmt_val(D)]
        prompt = f"Find the {ask} of the sinusoidal function $f(x) = {A}\\cos({sp.latex(B)}x) + ({D})$."
        sk = f"pre-u3-sinusoid-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 3, "sinusoidal-functions", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 3, "sinusoidal-functions", elo, prompt, fmt_val(ans), dists, expl))

    # 3B. Inverse trig compositions sin(arccos(a/b)), tan(arcsin(a/b)) (25: hard AP Precalc!)
    triples = [
        (3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10),
        (9, 12, 15), (20, 21, 29), (12, 35, 37), (9, 40, 41), (11, 60, 61),
    ]
    for idx in range(25):
        a, b, c = triples[idx % len(triples)]
        mode = idx // len(triples)
        elo = 1450 + (idx % 4) * 50
        if mode == 0:
            ans = sp.Rational(b, c)
            prompt = f"Evaluate $\\sin\\left(\\arccos\\left(\\frac{{{a}}}{{{c}}}\\right)\\right)$."
            expl = (
                f"Construct a right triangle with adjacent side ${a}$ and hypotenuse ${c}$; by Pythagoras, the opposite side is ${b}$. "
                f"Thus $\\sin(\\theta) = {sp.latex(ans)}$."
            )
            dists = [fmt_val(sp.Rational(a, c)), fmt_val(sp.Rational(b, a)), fmt_val(sp.Rational(a, b))]
        elif mode == 1:
            ans = sp.Rational(a, b)
            prompt = f"Evaluate $\\tan\\left(\\arcsin\\left(\\frac{{{a}}}{{{c}}}\\right)\\right)$."
            expl = (
                f"With opposite side ${a}$ and hypotenuse ${c}$, the adjacent side is ${b}$. "
                f"Thus $\\tan(\\theta) = \\frac{{\\text{{opp}}}}{{\\text{{adj}}}} = {sp.latex(ans)}$."
            )
            dists = [fmt_val(sp.Rational(b, a)), fmt_val(sp.Rational(b, c)), fmt_val(sp.Rational(a, c))]
        else:
            # Double angle sin(2 * arcsin(a/c)) = 2ab / c^2
            ans = sp.Rational(2 * a * b, c**2)
            prompt = f"If $\\theta = \\arcsin\\left(\\frac{{{a}}}{{{c}}}\\right)$, find $\\sin(2\\theta)$."
            expl = (
                f"Use the double-angle identity $\\sin(2\\theta) = 2\\sin\\theta\\cos\\theta$ with $\\sin\\theta = {a}/{c}$ and $\\cos\\theta = {b}/{c}$. "
                f"This yields $\\sin(2\\theta) = {sp.latex(ans)}$."
            )
            dists = [fmt_val(sp.Rational(2 * a, c)), fmt_val(sp.Rational(a * b, c**2)), fmt_val(sp.Rational(b**2 - a**2, c**2))]
        qs.append(mcq(f"pre-u3-invtrig-{idx + 1:02d}", 3, "inverse-trig", elo, prompt, fmt_val(ans), dists, expl))

    # 3C. Polar coordinates: rectangular <-> polar & limacon max r (25: hard!)
    polar_pts = [
        (3, 4, 1350), (5, 12, 1400), (6, 8, 1350), (8, 15, 1450), (7, 24, 1500),
        (-3, 4, 1400), (-5, -12, 1450), (9, -12, 1450), (-8, 15, 1500), (12, -16, 1450),
        (2, 2 * sp.sqrt(3), 1450), (3 * sp.sqrt(3), 3, 1450), (4, 4, 1400), (-5, 5, 1450), (6, -6 * sp.sqrt(3), 1500),
        (4, 3, 1400), (12, 5, 1400), (15, 8, 1450), (24, 7, 1500), (20, 21, 1550),
        (1, sp.sqrt(3), 1400), (5 * sp.sqrt(3), 5, 1500), (7, 7, 1450), (-6, 8, 1400), (9, 40, 1550),
    ]
    for i, (px, py, elo) in enumerate(polar_pts, 1):
        r_val = sp.simplify(sp.sqrt(px**2 + py**2))
        prompt = f"Convert the rectangular point $({sp.latex(px)}, {sp.latex(py)})$ to polar coordinates $(r, \\theta)$ with $r > 0$. Find $r$."
        expl = (
            f"Polar radius satisfies $r = \\sqrt{{x^2 + y^2}}$. "
            f"Substituting gives $r = \\sqrt{{({sp.latex(px)})^2 + ({sp.latex(py)})^2}} = {sp.latex(r_val)}$."
        )
        qs.append(mcq(f"pre-u3-polar-r-{i:02d}", 3, "polar-coordinates", elo, prompt, fmt_val(r_val),
                      [fmt_val(r_val**2), fmt_val(abs(px) + abs(py)), fmt_val(r_val + 1)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Functions Involving Parameters, Vectors, and Matrices (75 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Parametric equations: evaluate / eliminate parameter (25: 20 mcq, 5 frq)
    # x(t) = a*t + b, y(t) = c*t^2 + d -> find y when x = x0
    params = [
        (2, 1, 3, -2, 7, 1350, False), (3, -2, 2, 1, 7, 1400, False), (2, 3, 4, -5, 11, 1400, False),
        (4, -1, 2, 3, 7, 1400, False), (3, 1, 5, -4, 10, 1450, False), (2, -5, 3, 2, 3, 1450, False),
        (5, 2, 2, -1, 12, 1450, False), (2, 4, 6, -3, 10, 1450, False), (3, -4, 4, 5, 5, 1450, False),
        (4, 2, 3, -6, 14, 1500, False), (2, -3, 5, 1, 5, 1450, False), (3, 5, 2, -7, 14, 1500, False),
        (5, -3, 3, 4, 12, 1500, False), (2, 6, 4, -2, 12, 1450, False), (4, -5, 5, 2, 7, 1500, False),
        (3, 2, 6, -5, 11, 1500, False), (2, -7, 3, 8, 1, 1500, False), (5, 1, 4, -3, 16, 1550, False),
        (3, -1, 7, 2, 8, 1550, False), (4, 3, 5, -8, 15, 1550, False),
        (2, 1, 2, 3, 9, 1400, True), (3, 0, 4, -1, 6, 1400, True), (2, -2, 3, 5, 6, 1450, True),
        (4, 1, 2, -3, 9, 1450, True), (5, -2, 3, 1, 13, 1500, True),
    ]
    for i, (a, b, c, d, x0, elo, is_frq) in enumerate(params, 1):
        t0 = sp.Rational(x0 - b, a)
        y0 = sp.simplify(c * t0**2 + d)
        prompt = f"A curve is defined parametrically by $x(t) = {sp.latex(a * t + b)}$ and $y(t) = {sp.latex(c * t**2 + d)}$. Find $y$ when $x = {x0}$."
        expl = (
            f"Solve $x(t) = {x0}$ for $t$ to get $t = {sp.latex(t0)}$, then substitute into $y(t)$. "
            f"Thus $y = {c}({sp.latex(t0)})^2 + ({d}) = {sp.latex(y0)}$."
        )
        sk = f"pre-u4-param-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 4, "parametric-equations", elo, prompt + " Enter the exact value.", y0, expl))
        else:
            qs.append(mcq(sk, 4, "parametric-equations", elo, prompt, fmt_val(y0),
                          [fmt_val(t0), fmt_val(c * x0**2 + d), fmt_val(y0 + c)], expl))

    # 4B. Vectors: dot product & orthogonality (25: hard!)
    # Find k so u = <a, b> and v = <c, k> are orthogonal -> a*c + b*k = 0 -> k = -a*c/b
    vecs = [
        (3, 2, 4, 1350), (5, 3, -6, 1400), (4, -2, 3, 1400), (6, 4, -2, 1400),
        (7, 2, 4, 1450), (3, -5, 10, 1450), (8, 3, -6, 1450), (5, -4, 8, 1450),
        (9, 2, -4, 1450), (4, 5, -10, 1450), (6, -3, 5, 1500), (7, 4, -8, 1500),
        (2, -3, 9, 1400), (5, 2, 6, 1450), (8, -5, 10, 1500), (3, 4, -12, 1450),
        (9, -6, 4, 1500), (7, -2, 6, 1500), (4, 3, 9, 1500), (10, -4, 6, 1500),
        (6, 5, -15, 1550), (11, 2, -4, 1550), (8, 6, -9, 1550), (5, -3, 12, 1550),
        (7, 5, -10, 1600),
    ]
    for i, (a, b, c, elo) in enumerate(vecs, 1):
        k_val = sp.Rational(-a * c, b)
        prompt = f"Find the value of $k$ such that the vectors $\\vec{{u}} = \\langle {a}, {b} \\rangle$ and $\\vec{{v}} = \\langle {c}, k \\rangle$ are orthogonal."
        expl = (
            f"Two vectors are orthogonal when their dot product is zero: $({a})({c}) + ({b})k = 0$. "
            f"Solving gives $k = {sp.latex(k_val)}$."
        )
        qs.append(mcq(f"pre-u4-vec-orth-{i:02d}", 4, "vectors", elo, prompt, fmt_val(k_val),
                      [fmt_val(-k_val), fmt_val(sp.Rational(b * c, a)), fmt_val(a * c)], expl))

    # 4C. Matrices: 2x2 determinant & linear transformations (25: 20 mcq, 5 frq)
    mats = [
        (3, 2, 5, 4, 1300, False), (4, -1, 2, 5, 1350, False), (6, 3, -2, 4, 1350, False),
        (5, 2, 7, 3, 1350, False), (2, -4, 3, 6, 1400, False), (7, -2, 4, 3, 1400, False),
        (3, 5, -4, 2, 1400, False), (8, 3, 5, 2, 1400, False), (4, -3, 6, -2, 1450, False),
        (9, 2, 5, 1, 1400, False), (-3, 4, 2, 5, 1450, False), (6, -5, 3, -2, 1450, False),
        (5, 4, -3, 7, 1450, False), (7, 3, 2, -4, 1450, False), (-4, 6, 3, -5, 1500, False),
        (8, -3, 4, 2, 1450, False), (9, -4, 5, -2, 1500, False), (6, 7, 5, 6, 1450, False),
        (-5, 3, 4, -6, 1500, False), (10, -3, 6, -2, 1550, False),
        (4, 3, 2, 5, 1350, True), (5, -2, 3, 4, 1400, True), (6, 1, -4, 3, 1400, True),
        (7, -3, 2, 5, 1450, True), (8, 5, 3, 2, 1450, True),
    ]
    for i, (a, b, c, d, elo, is_frq) in enumerate(mats, 1):
        det = sp.Integer(a * d - b * c)
        prompt = f"Find the determinant of the $2 \\times 2$ matrix $A = \\begin{{bmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{bmatrix}}$."
        expl = (
            f"For a $2 \\times 2$ matrix, $\\det(A) = ad - bc$. "
            f"Substituting gives $({a})({d}) - ({b})({c}) = {det}$."
        )
        sk = f"pre-u4-det-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 4, "matrices", elo, prompt + " Enter the exact value.", det, expl))
        else:
            qs.append(mcq(sk, 4, "matrices", elo, prompt, fmt_val(det),
                          [fmt_val(a * d + b * c), fmt_val(b * c - a * d), fmt_val(a * b - c * d)], expl))

    return qs


def main() -> None:
    questions = build_unit1() + build_unit2() + build_unit3() + build_unit4()
    validate_batch(questions, expected_count=300, expected_units=4, min_hard=280)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 SymPy-verified, CED-aligned AP Precalculus questions across all 4 units.",
        questions,
    )


if __name__ == "__main__":
    main()
