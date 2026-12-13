"""Generate and SymPy-verify 300 original AP Calculus BC questions across all 10 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

import sympy as sp

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import fmt_val, make_frq, make_mcq, validate_batch, write_seed_sql

SLUG = "ap-calc-bc"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213174500_seed_ap_calc_bc_300.sql"
x, y, t, theta = sp.symbols("x y t theta", real=True)


def mcq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl)


def frq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: sp.Expr | int | float, expl: str) -> dict:
    return make_frq(SLUG, sk, u, topic, elo, prompt, ans, expl)


# ---------------------------------------------------------------------------
# Units 1-5: Core Calculus (24 each = 120)
# ---------------------------------------------------------------------------
def build_u1_to_u5() -> list[dict]:
    qs: list[dict] = []

    # Unit 1: Trig, radical-at-infinity, and factoring limits (24)
    for i, (a, b) in enumerate([(3, 2), (5, 4), (7, 3), (4, 5), (6, 7), (8, 5), (9, 2), (2, 9), (5, 6), (7, 4), (11, 3), (4, 7)], 1):
        ans1 = sp.Rational(a**2, 2 * b)
        qs.append(mcq(
            f"bc-u1-trig-{i:02d}", 1, "trig-limits", 1450 + (i % 3) * 50,
            f"Evaluate $\\lim_{{x \\to 0}} \\frac{{1 - \\cos({a}x)}}{{{b}x^2}}$.",
            fmt_val(ans1), [fmt_val(sp.Rational(a, b)), fmt_val(sp.Rational(a**2, b)), "0"],
            f"Use $\\lim_{{u \\to 0}} \\frac{{1 - \\cos u}}{{u^2}} = \\frac{{1}}{{2}}$ with $u = {a}x$. This gives $\\frac{{{a}^2}}{{2({b})}} = {sp.latex(ans1)}$.",
        ))
        # Radical limit as x -> -oo
        sq = (i + 1) ** 2
        ans2 = sp.Rational(-(i + 1), b)
        qs.append(mcq(
            f"bc-u1-inf-{i:02d}", 1, "limits-at-infinity", 1500 + (i % 3) * 50,
            f"Evaluate $\\lim_{{x \\to -\\infty}} \\frac{{\\sqrt{{{sq}x^2 + 3}}}}{{{b}x - 1}}$.",
            fmt_val(ans2), [fmt_val(-ans2), fmt_val(sp.Rational(sq, b)), "0"],
            f"For $x < 0$, $\\sqrt{{x^2}} = -x$, introducing a negative sign. Dividing by $x$ yields ${sp.latex(ans2)}$.",
        ))

    # Unit 2: Derivative definition & quotient/product slopes (24)
    for i, (c, a) in enumerate([(2, 1), (3, 1), (4, 2), (5, 1), (2, 3), (3, 2), (6, 1), (4, 1), (5, 2), (2, 4), (3, 3), (7, 1)], 1):
        expr = c * x**3 - 2 * x
        d = sp.diff(expr, x)
        ans1 = sp.simplify(d.subs(x, a))
        qs.append(mcq(
            f"bc-u2-deriv-{i:02d}", 2, "differentiation", 1350 + (i % 4) * 50,
            f"Find $f'({a})$ for $f(x) = {sp.latex(expr)}$.",
            fmt_val(ans1), [fmt_val(expr.subs(x, a)), fmt_val(-ans1), fmt_val(ans1 + c)],
            f"Differentiate term by term to get $f'(x) = {sp.latex(d)}$. Substituting $x = {a}$ yields ${sp.latex(ans1)}$.",
        ))
        # Quotient slope at x=1: (c*x + a)/(x + 1)
        q_expr = (c * x + a) / (x + 1)
        qd = sp.simplify(sp.diff(q_expr, x).subs(x, 1))
        qs.append(mcq(
            f"bc-u2-quot-{i:02d}", 2, "quotient-rule", 1400 + (i % 4) * 50,
            f"Find the slope of the tangent line to $y = \\frac{{{c}x + {a}}}{{x + 1}}$ at $x = 1$.",
            fmt_val(qd), [fmt_val(-qd), fmt_val(q_expr.subs(x, 1)), fmt_val(sp.Rational(c + a, 4))],
            f"Apply the quotient rule to $y = \\frac{{{c}x + {a}}}{{x + 1}}$ and evaluate at $x = 1$. The tangent slope is ${sp.latex(qd)}$.",
        ))

    # Unit 3: Implicit & Inverse derivatives (24)
    for i, (a, b, x0, y0) in enumerate([
        (1, 2, 1, 2), (2, 1, 1, 3), (3, 1, 2, 1), (1, 3, 2, 1), (2, 2, 1, 2), (4, 1, 1, 2),
        (1, 4, 2, 1), (3, 2, 1, 2), (2, 3, 2, 1), (5, 1, 1, 2), (1, 5, 2, 1), (4, 2, 1, 3),
    ], 1):
        F = a * x**2 + b * x * y + y**2
        K = int(F.subs({x: x0, y: y0}))
        ans = sp.simplify((-sp.diff(F, x) / sp.diff(F, y)).subs({x: x0, y: y0}))
        qs.append(mcq(
            f"bc-u3-imp-{i:02d}", 3, "implicit-differentiation", 1450 + (i % 4) * 50,
            f"Find $\\frac{{dy}}{{dx}}$ at $({x0}, {y0})$ on the curve ${sp.latex(F)} = {K}$.",
            fmt_val(ans), [fmt_val(-ans), fmt_val(1 / ans) if ans != 0 else "1", fmt_val(ans + 1)],
            f"Differentiate implicitly with respect to $x$ and solve for $\\frac{{dy}}{{dx}}$. Evaluating at $({x0}, {y0})$ gives ${sp.latex(ans)}$.",
        ))
        # Inverse derivative of f(x) = x^3 + a*x + b at x=1
        f_inv = x**3 + a * x + b
        y_val = int(f_inv.subs(x, 1))
        ans_inv = sp.Rational(1, int(sp.diff(f_inv, x).subs(x, 1)))
        qs.append(mcq(
            f"bc-u3-inv-{i:02d}", 3, "inverse-derivatives", 1500 + (i % 3) * 50,
            f"Let $f(x) = {sp.latex(f_inv)}$. Find $(f^{{-1}})'({y_val})$.",
            fmt_val(ans_inv), [fmt_val(1 / ans_inv), fmt_val(-ans_inv), fmt_val(ans_inv * 2)],
            f"Use $(f^{{-1}})'(b) = 1/f'(a)$ where $f(1) = {y_val}$. Since $f'(1) = {int(1/ans_inv)}$, $(f^{{-1}})'({y_val}) = {sp.latex(ans_inv)}$.",
        ))

    # Unit 4: L'Hopital's Rule & Related Rates (24)
    for i, (k, m) in enumerate([(2, 1), (3, 1), (4, 1), (5, 2), (6, 2), (3, 2), (4, 3), (5, 3), (7, 2), (8, 3), (6, 5), (9, 4)], 1):
        expr = (sp.exp(k * x) - 1 - k * x) / (m * x**2)
        ans = sp.limit(expr, x, 0)
        qs.append(mcq(
            f"bc-u4-lhop-{i:02d}", 4, "lhopitals-rule", 1500 + (i % 3) * 50,
            f"Evaluate $\\lim_{{x \\to 0}} \\frac{{e^{{{k}x}} - 1 - {k}x}}{{{m}x^2}}$.",
            fmt_val(ans), [fmt_val(sp.Rational(k, m)), fmt_val(sp.Rational(k**2, m)), "0"],
            f"Apply L'Hopital's Rule twice to the $0/0$ indeterminate form. This yields $\\frac{{{k}^2}}{{2({m})}} = {sp.latex(ans)}$.",
        ))
        # Related rates cone/circle
        ans_rr = 2 * sp.pi * k * m
        qs.append(mcq(
            f"bc-u4-rr-{i:02d}", 4, "related-rates", 1400 + (i % 4) * 50,
            f"A circle's radius grows at ${m}$ cm/s. Find $\\frac{{dA}}{{dt}}$ (in $\\text{{cm}}^2/\\text{{s}}$) when $r = {k}$ cm.",
            fmt_val(ans_rr), [fmt_val(sp.pi * k * m), fmt_val(2 * k * m), fmt_val(ans_rr * 2)],
            f"Differentiate $A = \\pi r^2$ with respect to $t$: $\\frac{{dA}}{{dt}} = 2\\pi r \\frac{{dr}}{{dt}} = {sp.latex(ans_rr)}$.",
        ))

    # Unit 5: MVT & Inflection Points (24)
    for i, k in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15], 1):
        # f(x) = x * e^(-x/k) -> inflection at x = 2k
        expr = x * sp.exp(-x / sp.Integer(k))
        infl = sp.Integer(2 * k)
        qs.append(mcq(
            f"bc-u5-infl-{i:02d}", 5, "concavity-inflection", 1500 + (i % 3) * 50,
            f"Find the $x$-coordinate of the inflection point of $f(x) = x e^{{-x/{k}}}$.",
            fmt_val(infl), [fmt_val(k), fmt_val(sp.Rational(k, 2)), fmt_val(3 * k)],
            f"Set $f''(x) = 0$ for $f(x) = x e^{{-x/{k}}}$. Solving gives $x = 2({k}) = {infl}$.",
        ))
        # MVT on x^2 on [0, 2k] -> c = k
        qs.append(mcq(
            f"bc-u5-mvt-{i:02d}", 5, "mean-value-theorem", 1350 + (i % 4) * 50,
            f"Find $c \\in (0, {2 * k})$ guaranteed by the Mean Value Theorem for $f(x) = x^2 - 3x$ on $[0, {2 * k}]$.",
            fmt_val(k), [fmt_val(2 * k), fmt_val(sp.Rational(k, 2)), fmt_val(k + 2)],
            f"For any quadratic, the MVT value $c$ is the midpoint of $[a, b]$. Here $c = {k}$.",
        ))

    return qs


# ---------------------------------------------------------------------------
# Unit 6: BC Integration (Parts, Partial Fractions, Improper Integrals) (36)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []

    # 6A. Improper integrals int_1^oo c / x^p dx = c / (p - 1) (12: 8 mcq, 4 frq)
    imp_p = [
        (3, 2, 1450, False), (6, 3, 1450, False), (8, 5, 1500, False), (4, 3, 1450, False),
        (9, 4, 1500, False), (5, 2, 1450, False), (12, 5, 1500, False), (10, 3, 1500, False),
        (6, 4, 1500, True), (8, 3, 1500, True), (15, 4, 1550, True), (12, 7, 1550, True),
    ]
    for i, (c, p, elo, is_frq) in enumerate(imp_p, 1):
        ans = sp.Rational(c, p - 1)
        prompt = f"Evaluate the improper integral $\\int_1^\\infty \\frac{{{c}}}{{x^{{{p}}}}}\\,dx$."
        expl = (
            f"For $p > 1$, $\\int_1^\\infty x^{{-p}}\\,dx = \\frac{{1}}{{p - 1}}$. "
            f"Multiplying by ${c}$ gives $\\frac{{{c}}}{{{p - 1}}} = {sp.latex(ans)}$."
        )
        sk = f"bc-u6-improper-p-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 6, "improper-integrals", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 6, "improper-integrals", elo, prompt, fmt_val(ans),
                          [fmt_val(sp.Rational(c, p)), "Diverges", fmt_val(ans * 2)], expl))

    # 6B. Improper exponential integrals int_0^oo a * e^(-k*x) dx = a/k (12)
    for i, (a, k) in enumerate([(4, 2), (9, 3), (5, 2), (10, 4), (12, 3), (7, 2), (15, 5), (8, 3), (6, 5), (14, 4), (18, 6), (11, 2)], 1):
        ans = sp.Rational(a, k)
        prompt = f"Evaluate the improper integral $\\int_0^\\infty {a} e^{{-{k}x}}\\,dx$."
        expl = (
            f"Compute $\\lim_{{b \\to \\infty}} \\left[-\\frac{{{a}}}{{{k}}} e^{{-{k}x}}\\right]_0^b = 0 - \\left(-\\frac{{{a}}}{{{k}}}\\right) = {sp.latex(ans)}$."
        )
        qs.append(mcq(f"bc-u6-improper-exp-{i:02d}", 6, "improper-integrals", 1450 + (i % 4) * 50,
                      prompt, fmt_val(ans), [fmt_val(a * k), "Diverges", fmt_val(-ans)], expl))

    # 6C. Integration by parts: int_0^1 c * x * e^(x) dx = c (12: hard!)
    # int_0^1 x * e^x dx = [x e^x - e^x]_0^1 = 0 - (-1) = 1!
    # More generally, int_0^a x * e^(x/a) dx = a^2 (clean integer!)
    for i, a in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 1):
        ans = sp.Integer(a**2)
        prompt = f"Use integration by parts to evaluate $\\int_0^{{{a}}} x e^{{x/{a}}}\\,dx$."
        expl = (
            f"Let $u = x$, $dv = e^{{x/{a}}}\\,dx$, so $du = dx$ and $v = {a}e^{{x/{a}}}$. "
            f"Evaluating $[{a}x e^{{x/{a}}} - {a**2} e^{{x/{a}}}]_0^{{{a}}}$ gives $0 - (-{a**2}) = {ans}$."
        )
        qs.append(mcq(f"bc-u6-ibp-{i:02d}", 6, "integration-by-parts", 1500 + (i % 4) * 50,
                      prompt, fmt_val(ans), [fmt_val(a), fmt_val(a**2 * sp.E), fmt_val(2 * a**2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 7: BC Differential Equations (Euler's Method & Logistic ODE) (36)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []

    # 7A. Euler's Method (2 steps of size h) for dy/dx = a*x + b*y (18: 12 mcq, 6 frq)
    euler_cases = [
        (1, 1, 0, 1, sp.Rational(1, 2), 1450, False), (2, 1, 0, 2, sp.Rational(1, 2), 1500, False),
        (1, 2, 0, 1, sp.Rational(1, 2), 1500, False), (2, -1, 1, 2, sp.Rational(1, 2), 1500, False),
        (1, 1, 1, 2, 1, 1450, False), (2, 1, 1, 1, 1, 1450, False),
        (3, -1, 0, 2, 1, 1500, False), (1, 2, 0, 3, sp.Rational(1, 2), 1550, False),
        (2, 1, 0, 4, sp.Rational(1, 2), 1500, False), (1, -1, 2, 3, 1, 1500, False),
        (3, 1, 0, 1, sp.Rational(1, 2), 1550, False), (2, 2, 0, 1, sp.Rational(1, 2), 1550, False),
        (1, 1, 0, 2, 1, 1450, True), (2, 1, 0, 1, 1, 1500, True), (1, 2, 0, 1, 1, 1500, True),
        (2, -1, 0, 4, sp.Rational(1, 2), 1550, True), (1, 1, 1, 1, 1, 1500, True), (3, 1, 0, 2, 1, 1550, True),
    ]
    for i, (a, b, x0, y0, h, elo, is_frq) in enumerate(euler_cases, 1):
        m0 = a * x0 + b * y0
        x1 = x0 + h
        y1 = y0 + h * m0
        m1 = a * x1 + b * y1
        x2 = x1 + h
        y2 = sp.simplify(y1 + h * m1)
        prompt = (
            f"Let $y = f(x)$ satisfy $\\frac{{dy}}{{dx}} = {a}x + ({b})y$ with $f({x0}) = {y0}$. "
            f"Use Euler's method with two equal steps of size $\\Delta x = {sp.latex(h)}$ to approximate $f({sp.latex(x2)})$."
        )
        expl = (
            f"Step 1: $y_1 = {y0} + ({sp.latex(h)})({sp.latex(m0)}) = {sp.latex(y1)}$ at $x_1 = {sp.latex(x1)}$. "
            f"Step 2: $y_2 = {sp.latex(y1)} + ({sp.latex(h)})({sp.latex(m1)}) = {sp.latex(y2)}$."
        )
        sk = f"bc-u7-euler-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 7, "eulers-method", elo, prompt + " Enter the exact value.", y2, expl))
        else:
            qs.append(mcq(sk, 7, "eulers-method", elo, prompt, fmt_val(y2),
                          [fmt_val(y1), fmt_val(y0 + 2 * h * m0), fmt_val(y2 + 1)], expl))

    # 7B. Logistic differential equations dP/dt = k*P*(L - P) -> fastest growth at P = L/2 (18: hard!)
    log_cases = [
        (200, 1400), (400, 1400), (600, 1450), (800, 1450), (1000, 1400), (1200, 1450),
        (500, 1450), (900, 1450), (1500, 1500), (2000, 1450), (300, 1450), (700, 1500),
        (1400, 1500), (1600, 1500), (1800, 1500), (2400, 1550), (3000, 1550), (4000, 1550),
    ]
    for i, (L, elo) in enumerate(log_cases, 1):
        half = sp.Integer(L // 2)
        if i % 2 == 1:
            ans = half
            ask = "population $P$ at which the population is growing fastest"
            expl = (
                f"A logistic population $\\frac{{dP}}{{dt}} = kP({L} - P)$ grows fastest at half its carrying capacity $L/2$. "
                f"Here $L = {L}$, so maximum growth occurs at $P = {half}$."
            )
            dists = [fmt_val(L), fmt_val(L // 4), "0"]
        else:
            ans = sp.Integer(L)
            ask = "$\\lim_{t \\to \\infty} P(t)$ given $P(0) = 50$"
            expl = (
                f"For any positive initial population $P(0) > 0$, a logistic solution approaches carrying capacity $L$. "
                f"From $\\frac{{dP}}{{dt}} = 0.002P({L} - P)$, $\\lim_{{t \\to \\infty}} P(t) = {L}$."
            )
            dists = [fmt_val(half), "infinity", "0"]
        prompt = f"A population satisfies the logistic differential equation $\\frac{{dP}}{{dt}} = 0.002P({L} - P)$. Find the {ask}."
        qs.append(mcq(f"bc-u7-logistic-{i:02d}", 7, "logistic-odes", elo, prompt, fmt_val(ans), dists, expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 8: Arc Length & Volumes (28)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []

    # 8A. Arc length of y = (2/3) * x^(3/2) on [a, b] -> sqrt(1 + x) integrates cleanly! (14)
    # Also linear/scaled f(x) = m*x + c -> L = (b-a)*sqrt(1 + m^2) using Pythagorean triples!
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    for i in range(1, 15):
        a, b_tr, c = triples[i % len(triples)]
        # y = (a/b_tr)*x on [0, b_tr * k] -> L = c * k
        k = (i // 4) + 1
        x_end = b_tr * k
        ans = sp.Integer(c * k)
        prompt = f"Find the arc length of $y = \\frac{{{a}}}{{{b_tr}}}x + {i}$ on the interval $[0, {x_end}]$."
        expl = (
            f"Use $L = \\int_0^{{{x_end}}} \\sqrt{{1 + (y')^2}}\\,dx = \\int_0^{{{x_end}}} \\sqrt{{1 + ({a}/{b_tr})^2}}\\,dx = {x_end} \\cdot \\frac{{{c}}}{{{b_tr}}} = {ans}$."
        )
        qs.append(mcq(f"bc-u8-arclen-{i:02d}", 8, "arc-length", 1400 + (i % 4) * 50, prompt, fmt_val(ans),
                      [fmt_val(a * k), fmt_val(x_end), fmt_val(ans + k)], expl))

    # 8B. Arc length of y = (2/3) x^(3/2) on [0, k] -> 2/3 * ((1+k)^(3/2) - 1) (14: pick k = n^2 - 1 -> clean rational!)
    ks = [3, 8, 15, 24, 35, 48, 63, 80, 99, 120, 143, 168, 195, 224]
    for i, k in enumerate(ks, 1):
        ans = sp.simplify(sp.Rational(2, 3) * ((1 + k) ** sp.Rational(3, 2) - 1))
        prompt = f"Find the exact arc length of $y = \\frac{{2}}{{3}}x^{{3/2}}$ from $x = 0$ to $x = {k}$."
        expl = (
            f"Since $y' = x^{{1/2}}$, $L = \\int_0^{{{k}}} \\sqrt{{1 + x}}\\,dx = \\left[\\frac{{2}}{{3}}(1 + x)^{{3/2}}\\right]_0^{{{k}}} = {sp.latex(ans)}$."
        )
        qs.append(mcq(f"bc-u8-arclen-curve-{i:02d}", 8, "arc-length", 1500 + (i % 4) * 50, prompt, fmt_val(ans),
                      [fmt_val(ans + sp.Rational(2, 3)), fmt_val(sp.Rational(3, 2) * ans), fmt_val(k)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 9: Parametric, Polar, and Vector-Valued Functions (40)
# ---------------------------------------------------------------------------
def build_unit9() -> list[dict]:
    qs: list[dict] = []

    # 9A. Parametric dy/dx and vector speed (20: 15 mcq, 5 frq)
    param_cases = [
        (t**2 + 1, t**3 - 3 * t, 2, 1450, False), (2 * t**2, t**3 + t, 1, 1400, False),
        (t**3, 3 * t**2 + 2, 2, 1450, False), (t**2 - 2 * t, t**3, 2, 1450, False),
        (3 * t**2, 2 * t**3 - t, 1, 1450, False), (t**2 + 4 * t, 2 * t**2 - 1, 1, 1400, False),
        (sp.exp(2 * t), sp.exp(3 * t), 0, 1500, False), (sp.sin(t), sp.cos(2 * t), sp.pi / 6, 1550, False),
        (t**3 - t, t**2 + 3 * t, 2, 1500, False), (2 * t**3, 3 * t**2 + 6 * t, 1, 1500, False),
        (t**2 + 2 * t, t**3 - t, 2, 1500, False), (4 * t**2, t**3 + 5 * t, 1, 1450, False),
        (t**3 + 2, 6 * t**2 - 4 * t, 1, 1450, False), (2 * t**2 - t, t**3 + 2 * t, 2, 1500, False),
        (sp.ln(t), t**2, 2, 1550, False),
        (t**2, t**3 + 3 * t, 1, 1450, True), (3 * t**2, 2 * t**3, 2, 1450, True),
        (t**2 + t, 3 * t**2, 2, 1500, True), (2 * t**3, 3 * t**2, 1, 1500, True), (t**2 - 1, t**3 - 3 * t, 2, 1550, True),
    ]
    for i, (xt, yt, t0, elo, is_frq) in enumerate(param_cases, 1):
        dydx = sp.simplify((sp.diff(yt, t) / sp.diff(xt, t)).subs(t, t0))
        prompt = f"A curve is given parametrically by $x(t) = {sp.latex(xt)}$ and $y(t) = {sp.latex(yt)}$. Find $\\frac{{dy}}{{dx}}$ at $t = {sp.latex(t0)}$."
        expl = (
            f"For parametric curves, $\\frac{{dy}}{{dx}} = \\frac{{dy/dt}}{{dx/dt}}$. "
            f"Evaluating $\\frac{{{sp.latex(sp.diff(yt, t))}}}{{{sp.latex(sp.diff(xt, t))}}}$ at $t = {sp.latex(t0)}$ gives ${sp.latex(dydx)}$."
        )
        sk = f"bc-u9-param-slope-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 9, "parametric-calculus", elo, prompt + " Enter the exact value.", dydx, expl))
        else:
            qs.append(mcq(sk, 9, "parametric-calculus", elo, prompt, fmt_val(dydx),
                          [fmt_val(1 / dydx) if dydx != 0 else "1", fmt_val(-dydx), fmt_val(sp.diff(yt, t).subs(t, t0))], expl))

    # 9B. Polar area A = 1/2 int r^2 dtheta (20: hard BC classics!)
    # r = a (circle sector), r = a*cos(theta) (full circle pi*a^2/4), r = a*sin(2*theta) (one petal pi*a^2/8)
    for i, a in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 12], 1):
        # One petal of r = a*sin(2*theta) on [0, pi/2] -> A = 1/2 * int_0^(pi/2) a^2 sin^2(2t) dt = pi*a^2/8
        ans1 = sp.simplify(sp.Rational(1, 2) * sp.integrate((a * sp.sin(2 * theta)) ** 2, (theta, 0, sp.pi / 2)))
        qs.append(mcq(
            f"bc-u9-polar-petal-{i:02d}", 9, "polar-area", 1500 + (i % 4) * 50,
            f"Find the area of ONE petal of the polar rose $r = {a}\\sin(2\\theta)$ (from $\\theta = 0$ to $\\theta = \\frac{{\\pi}}{{2}}$).",
            fmt_val(ans1), [fmt_val(ans1 * 2), fmt_val(ans1 * 4), fmt_val(sp.pi * a**2)],
            f"Use polar area $A = \\frac{{1}}{{2}} \\int_0^{{\\pi/2}} ({a}\\sin(2\\theta))^2\\,d\\theta$. Evaluating gives ${sp.latex(ans1)}$.",
        ))
        # Circle r = a*cos(theta) on [0, pi] -> A = pi*a^2/4
        ans2 = sp.simplify(sp.Rational(1, 2) * sp.integrate((a * sp.cos(theta)) ** 2, (theta, 0, sp.pi)))
        qs.append(mcq(
            f"bc-u9-polar-circ-{i:02d}", 9, "polar-area", 1450 + (i % 4) * 50,
            f"Find the total area enclosed by the polar curve $r = {a}\\cos(\\theta)$.",
            fmt_val(ans2), [fmt_val(ans2 * 2), fmt_val(sp.pi * a**2), fmt_val(ans2 / 2)],
            f"The circle $r = {a}\\cos(\\theta)$ is traced once on $[0, \\pi]$ with radius ${a}/2$, so $A = \\frac{{1}}{{2}}\\int_0^\\pi {a}^2\\cos^2\\theta\\,d\\theta = {sp.latex(ans2)}$.",
        ))

    return qs


# ---------------------------------------------------------------------------
# Unit 10: Infinite Sequences and Series (40)
# ---------------------------------------------------------------------------
def build_unit10() -> list[dict]:
    qs: list[dict] = []

    # 10A. Geometric series sums (14: 10 mcq, 4 frq)
    geos = [
        (3, sp.Rational(1, 2), 1350, False), (5, sp.Rational(1, 3), 1400, False),
        (4, sp.Rational(2, 3), 1450, False), (6, sp.Rational(-1, 2), 1450, False),
        (8, sp.Rational(1, 4), 1400, False), (9, sp.Rational(-1, 3), 1450, False),
        (7, sp.Rational(2, 5), 1450, False), (10, sp.Rational(-2, 3), 1500, False),
        (12, sp.Rational(3, 4), 1500, False), (5, sp.Rational(-3, 5), 1500, False),
        (4, sp.Rational(1, 2), 1400, True), (6, sp.Rational(1, 3), 1450, True),
        (9, sp.Rational(1, 4), 1450, True), (10, sp.Rational(-1, 4), 1500, True),
    ]
    for i, (a, r_val, elo, is_frq) in enumerate(geos, 1):
        ans = sp.simplify(a / (1 - r_val))
        prompt = f"Find the exact sum of the infinite geometric series $\\sum_{{n=0}}^\\infty {a}\\left({sp.latex(r_val)}\\right)^n$."
        expl = (
            f"For $|r| < 1$, a geometric series starting at $n = 0$ sums to $\\frac{{a}}{{1 - r}}$. "
            f"Substituting $a = {a}$ and $r = {sp.latex(r_val)}$ gives ${sp.latex(ans)}$."
        )
        sk = f"bc-u10-geo-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 10, "geometric-series", elo, prompt + " Enter the exact value.", ans, expl))
        else:
            qs.append(mcq(sk, 10, "geometric-series", elo, prompt, fmt_val(ans),
                          [fmt_val(a / (1 + r_val)), fmt_val(a * r_val / (1 - r_val)), "Diverges"], expl))

    # 10B. Radius of convergence via Ratio Test (13: hard!)
    # sum (x - c)^n / (k^n * n) -> R = k; sum (k*x)^n / n^2 -> R = 1/k
    for i, k in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 20], 1):
        if i % 2 == 1:
            ans = sp.Integer(k)
            prompt = f"Find the radius of convergence $R$ of the power series $\\sum_{{n=1}}^\\infty \\frac{{(x - 2)^n}}{{{k}^n \\cdot n}}$."
            expl = (
                f"By the Ratio Test, $\\lim_{{n \\to \\infty}} \\left|\\frac{{a_{{n+1}}}}{{a_n}}\\right| = \\frac{{|x - 2|}}{{{k}}} < 1$. "
                f"Thus the radius of convergence is $R = {k}$."
            )
            dists = [fmt_val(sp.Rational(1, k)), "infinity", "0"]
        else:
            ans = sp.Rational(1, k)
            prompt = f"Find the radius of convergence $R$ of the power series $\\sum_{{n=1}}^\\infty \\frac{{({k}x)^n}}{{n^2}}$."
            expl = (
                f"By the Ratio Test, $\\lim_{{n \\to \\infty}} \\left|\\frac{{a_{{n+1}}}}{{a_n}}\\right| = {k}|x| < 1 \\implies |x| < \\frac{{1}}{{{k}}}$. "
                f"Thus $R = {sp.latex(ans)}$."
            )
            dists = [fmt_val(k), "infinity", "1"]
        qs.append(mcq(f"bc-u10-roc-{i:02d}", 10, "radius-of-convergence", 1500 + (i % 4) * 50,
                      prompt, fmt_val(ans), dists, expl))

    # 10C. Taylor / Maclaurin coefficients: coefficient of x^n in e^(kx) or sin(kx) or cos(kx) (13: hard BC classics!)
    taylor_cases = [
        (sp.exp(2 * x), 3, 1450), (sp.exp(3 * x), 2, 1450), (sp.exp(2 * x), 4, 1500),
        (sp.exp(-2 * x), 3, 1500), (sp.exp(3 * x), 3, 1500), (sp.sin(2 * x), 3, 1500),
        (sp.cos(2 * x), 2, 1450), (sp.cos(2 * x), 4, 1550), (sp.sin(3 * x), 3, 1550),
        (sp.cos(3 * x), 2, 1500), (sp.exp(-3 * x), 2, 1500), (sp.sin(2 * x), 5, 1600),
        (sp.cos(3 * x), 4, 1650),
    ]
    for i, (expr, deg, elo) in enumerate(taylor_cases, 1):
        coeff = sp.simplify(sp.diff(expr, x, deg).subs(x, 0) / sp.factorial(deg))
        prompt = f"Find the coefficient of $x^{{{deg}}}$ in the Maclaurin series for $f(x) = {sp.latex(expr)}$."
        expl = (
            f"The Maclaurin coefficient of $x^{{{deg}}}$ is $\\frac{{f^{{({deg})}}(0)}}{{{deg}!}}$. "
            f"Computing $f^{{({deg})}}(0) = {sp.latex(sp.diff(expr, x, deg).subs(x, 0))}$ and dividing by ${int(sp.factorial(deg))}$ gives ${sp.latex(coeff)}$."
        )
        qs.append(mcq(f"bc-u10-taylor-{i:02d}", 10, "taylor-series", elo, prompt, fmt_val(coeff),
                      [fmt_val(coeff * sp.factorial(deg)), fmt_val(-coeff), fmt_val(coeff / 2)], expl))

    return qs


def main() -> None:
    questions = (
        build_u1_to_u5()
        + build_unit6()
        + build_unit7()
        + build_unit8()
        + build_unit9()
        + build_unit10()
    )
    validate_batch(questions, expected_count=300, expected_units=10, min_hard=280)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 SymPy-verified, CED-aligned AP Calculus BC questions across all 10 units.",
        questions,
    )


if __name__ == "__main__":
    main()
