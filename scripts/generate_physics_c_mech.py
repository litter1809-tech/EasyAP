"""Generate and SymPy-verify 300 original AP Physics C: Mechanics questions across all 7 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

import sympy as sp

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import fmt_val, make_frq, make_mcq, validate_batch, write_seed_sql

SLUG = "ap-physics-c-mech"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213161000_seed_ap_physics_c_mech_300.sql"
x, t = sp.symbols("x t", real=True)


def mcq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl)


def frq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: sp.Expr | int | float, expl: str) -> dict:
    return make_frq(SLUG, sk, u, topic, elo, prompt, ans, expl)


# ---------------------------------------------------------------------------
# Unit 1: Kinematics (44 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. Calculus kinematics: integrate a(t) -> v(t) or x(t) (22: 18 mcq, 4 frq)
    accel_cases = [
        (6 * t, 2, 0, 3, 1350, False), (4 * t + 2, 3, 1, 2, 1350, False),
        (12 * t**2, 1, 0, 2, 1400, False), (6 * t - 4, 5, 0, 3, 1400, False),
        (3 * t**2 + 2 * t, 0, 1, 2, 1450, False), (8 * t - 6, 2, 0, 4, 1450, False),
        (9 * t**2 - 4, 1, 2, 2, 1500, False), (6 * t + 5, 0, 0, 2, 1350, False),
        (12 * t**2 - 6 * t, 2, 0, 2, 1500, False), (4 * t - 2, 6, 1, 3, 1400, False),
        (15 * t**2, 0, 0, 2, 1450, False), (6 * t + 8, 1, 0, 3, 1400, False),
        (12 * t**2 + 4, 0, 1, 2, 1500, False), (18 * t**2 - 12 * t, 3, 0, 2, 1550, False),
        (6 * t - 10, 4, 0, 3, 1450, False), (9 * t**2 + 6 * t, 1, 0, 2, 1500, False),
        (24 * t**2 - 6, 2, 1, 1, 1550, False), (6 * t**2 + 4 * t, 0, 0, 3, 1550, False),
        (6 * t + 2, 1, 0, 2, 1400, True), (12 * t**2, 2, 0, 1, 1450, True),
        (6 * t - 2, 3, 1, 2, 1450, True), (9 * t**2 + 2, 0, 0, 2, 1500, True),
    ]
    for i, (a_expr, v0, x0, t1, elo, is_frq) in enumerate(accel_cases, 1):
        v_expr = sp.integrate(a_expr, t) + v0
        x_expr = sp.integrate(v_expr, t) + x0
        ans = sp.simplify(x_expr.subs(t, t1))
        prompt = (
            f"A particle moves along the $x$-axis with acceleration $a(t) = {sp.latex(a_expr)}\\,\\text{{m/s}}^2$, "
            f"initial velocity $v(0) = {v0}$ m/s, and initial position $x(0) = {x0}$ m. "
            f"Find its position $x({t1})$ (in m)."
        )
        expl = (
            f"Integrate $a(t)$ twice and apply initial conditions $v(0) = {v0}$ and $x(0) = {x0}$. "
            f"Here $v(t) = {sp.latex(v_expr)}$ and $x(t) = {sp.latex(x_expr)}$, giving $x({t1}) = {sp.latex(ans)}$ m."
        )
        sk = f"mech-u1-int-kin-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "calculus-kinematics", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 1, "calculus-kinematics", elo, prompt, fmt_val(ans),
                          [fmt_val(v_expr.subs(t, t1)), fmt_val(ans - v0 * t1), fmt_val(ans + 4)], expl))

    # 1B. Projectile motion (22: 18 mcq, 4 frq)
    # Launch speed v0, angle 30/45/60 (or horizontal from cliff), g = 10 m/s^2
    projs = [
        (20, 30, 1250, False), (30, 30, 1300, False), (40, 30, 1350, False),
        (20, 45, 1350, False), (30, 45, 1400, False), (40, 45, 1400, False),
        (20, 60, 1400, False), (40, 60, 1450, False), (50, 30, 1350, False),
        (60, 30, 1400, False), (50, 45, 1450, False), (60, 45, 1450, False),
        (10, 45, 1350, False), (16, 30, 1400, False), (24, 30, 1450, False),
        (28, 30, 1450, False), (36, 30, 1500, False), (44, 30, 1500, False),
        (20, 30, 1350, True), (40, 30, 1400, True), (20, 45, 1450, True), (40, 45, 1500, True),
    ]
    for i, (v0, deg, elo, is_frq) in enumerate(projs, 1):
        rad = sp.rad(deg)
        g = sp.Integer(10)
        if i % 2 == 1:
            ans = sp.simplify((v0 * sp.sin(rad)) ** 2 / (2 * g))
            q_ask = "maximum height (in m)"
            expl = (
                f"Maximum height is $H = \\frac{{(v_0 \\sin\\theta)^2}}{{2g}}$. "
                f"With $v_0 = {v0}$ m/s, $\\theta = {deg}^\\circ$, and $g = 10\\,\\text{{m/s}}^2$, $H = {sp.latex(ans)}$ m."
            )
            dists = [fmt_val(ans * 2), fmt_val(v0**2 / (2 * g)), fmt_val(ans / 2)]
        else:
            ans = sp.simplify(v0**2 * sp.sin(2 * rad) / g)
            q_ask = "horizontal range (in m)"
            expl = (
                f"Level-ground range is $R = \\frac{{v_0^2 \\sin(2\\theta)}}{{g}}$. "
                f"Substituting $v_0 = {v0}$ m/s, $\\theta = {deg}^\\circ$, and $g = 10\\,\\text{{m/s}}^2$ gives $R = {sp.latex(ans)}$ m."
            )
            dists = [fmt_val(ans / 2), fmt_val(v0**2 / g), fmt_val(ans * 2)]
        prompt = f"A projectile is launched from level ground at $v_0 = {v0}$ m/s at ${deg}^\\circ$ above the horizontal. Using $g = 10\\,\\text{{m/s}}^2$, find its {q_ask}."
        sk = f"mech-u1-proj-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "projectile-motion", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 1, "projectile-motion", elo, prompt, fmt_val(ans), dists, expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Newton's Laws of Motion (44 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Atwood machine acceleration & tension (16: 12 mcq, 4 frq)
    atwoods = [
        (3, 5, 1250, False), (2, 6, 1300, False), (4, 6, 1350, False), (3, 7, 1350, False),
        (5, 7, 1400, False), (2, 8, 1400, False), (4, 8, 1400, False), (5, 10, 1450, False),
        (3, 9, 1450, False), (6, 9, 1450, False), (4, 12, 1500, False), (7, 13, 1500, False),
        (2, 3, 1350, True), (3, 6, 1400, True), (4, 10, 1450, True), (5, 15, 1500, True),
    ]
    for i, (m1, m2, elo, is_frq) in enumerate(atwoods, 1):
        g = sp.Integer(10)
        acc = sp.Rational((m2 - m1) * g, m1 + m2)
        tens = sp.Rational(2 * m1 * m2 * g, m1 + m2)
        if i % 2 == 1:
            ans = acc
            ask = "magnitude of the acceleration (in $\\text{m/s}^2$)"
            expl = (
                f"For an ideal Atwood machine, $a = \\frac{{m_2 - m_1}}{{m_1 + m_2}}g$. "
                f"With $m_1 = {m1}$ kg, $m_2 = {m2}$ kg, and $g = 10\\,\\text{{m/s}}^2$, $a = {sp.latex(ans)}\\,\\text{{m/s}}^2$."
            )
            dists = [fmt_val(sp.Rational((m2 - m1) * g, m2)), fmt_val(g), fmt_val(acc / 2)]
        else:
            ans = tens
            ask = "tension in the string (in N)"
            expl = (
                f"Solving $m_2 g - T = m_2 a$ and $T - m_1 g = m_1 a$ gives $T = \\frac{{2 m_1 m_2}}{{m_1 + m_2}}g$. "
                f"Substituting gives $T = {sp.latex(ans)}$ N."
            )
            dists = [fmt_val(m1 * g), fmt_val(m2 * g), fmt_val(sp.Rational((m1 + m2) * g, 2))]
        prompt = f"Two blocks of masses $m_1 = {m1}$ kg and $m_2 = {m2}$ kg hang over a massless, frictionless pulley. Using $g = 10\\,\\text{{m/s}}^2$, find the {ask}."
        sk = f"mech-u2-atwood-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 2, "newtons-laws", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 2, "newtons-laws", elo, prompt, fmt_val(ans), dists, expl))

    # 2B. Linear drag force F_d = -b*v (terminal velocity & acceleration at v) (14: hard AP C classic!)
    drags = [
        (2, 4, 2, 1400), (3, 6, 3, 1450), (4, 5, 4, 1450), (5, 2, 10, 1500),
        (6, 3, 10, 1500), (2, 5, 2, 1450), (8, 4, 10, 1500), (3, 5, 3, 1500),
        (4, 8, 2, 1550), (10, 5, 10, 1550), (5, 4, 5, 1550), (6, 4, 6, 1600),
        (8, 5, 8, 1600), (9, 3, 15, 1650),
    ]
    for i, (m, b, v_cur, elo) in enumerate(drags, 1):
        g = sp.Integer(10)
        if i % 2 == 1:
            ans = sp.Rational(m * g, b)
            prompt = f"An object of mass $m = {m}$ kg falls from rest under gravity ($g = 10\\,\\text{{m/s}}^2$) and linear drag $F_d = -bv$ with $b = {b}$ kg/s. Find its terminal speed (in m/s)."
            expl = (
                f"At terminal speed, net force is zero: $mg - bv_t = 0 \\implies v_t = mg/b$. "
                f"Substituting gives $v_t = ({m})(10)/{b} = {sp.latex(ans)}$ m/s."
            )
            dists = [fmt_val(sp.Rational(b, m * g)), fmt_val(sp.Rational(m, b)), fmt_val(ans * 2)]
        else:
            ans = sp.Rational(m * g - b * v_cur, m)
            prompt = f"An object of mass $m = {m}$ kg falls under gravity ($g = 10\\,\\text{{m/s}}^2$) with drag $F_d = -bv$ ($b = {b}$ kg/s). Find its downward acceleration (in $\\text{{m/s}}^2$) when $v = {v_cur}$ m/s."
            expl = (
                f"Newton's second law gives $ma = mg - bv \\implies a = g - (b/m)v$. "
                f"At $v = {v_cur}$ m/s, $a = 10 - ({b}/{m})({v_cur}) = {sp.latex(ans)}\\,\\text{{m/s}}^2$."
            )
            dists = [fmt_val(g), fmt_val(sp.Rational(b * v_cur, m)), fmt_val(g + sp.Rational(b * v_cur, m))]
        qs.append(mcq(f"mech-u2-drag-{i:02d}", 2, "resistive-forces", elo, prompt, fmt_val(ans), dists, expl))

    # 2C. Stacked blocks (max force before top block slips) (14: hard!)
    # Top m1, bottom m2 on frictionless floor, static friction mu between them -> F_max = mu * g * (m1 + m2)
    stacks = [
        (2, 6, sp.Rational(1, 2), 1400), (3, 5, sp.Rational(2, 5), 1450),
        (4, 8, sp.Rational(1, 4), 1450), (2, 8, sp.Rational(3, 5), 1500),
        (5, 10, sp.Rational(2, 5), 1500), (3, 7, sp.Rational(1, 2), 1450),
        (4, 6, sp.Rational(3, 10), 1500), (6, 9, sp.Rational(1, 3), 1550),
        (2, 10, sp.Rational(1, 4), 1500), (5, 7, sp.Rational(1, 2), 1550),
        (3, 9, sp.Rational(1, 3), 1550), (4, 12, sp.Rational(1, 4), 1600),
        (6, 14, sp.Rational(3, 10), 1600), (5, 15, sp.Rational(2, 5), 1650),
    ]
    for i, (m1, m2, mu, elo) in enumerate(stacks, 1):
        g = sp.Integer(10)
        F_max = sp.simplify(mu * g * (m1 + m2))
        prompt = (
            f"Block A ($m_1 = {m1}$ kg) rests on top of Block B ($m_2 = {m2}$ kg) on a frictionless floor. "
            f"The coefficient of static friction between A and B is $\\mu_s = {sp.latex(mu)}$. "
            f"Using $g = 10\\,\\text{{m/s}}^2$, find the maximum horizontal force $F$ (in N) applied to Block B so A does not slip."
        )
        expl = (
            f"Block A's maximum acceleration is $a_{{max}} = \\mu_s g$, so the maximum force on the two-block system is $F_{{max}} = (m_1 + m_2)\\mu_s g$. "
            f"Substituting gives $F_{{max}} = ({m1} + {m2})({sp.latex(mu)})(10) = {sp.latex(F_max)}$ N."
        )
        qs.append(mcq(f"mech-u2-stacked-{i:02d}", 2, "friction", elo, prompt, fmt_val(F_max),
                      [fmt_val(mu * m1 * g), fmt_val(mu * m2 * g), fmt_val(F_max / 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: Work, Energy, and Power (44 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Variable force work W = int F(x) dx (16: 12 mcq, 4 frq)
    work_f = [
        (3 * x**2 + 2 * x, 0, 2, 1300, False), (6 * x**2 - 4 * x, 1, 3, 1350, False),
        (4 * x**3 - 6 * x, 0, 2, 1400, False), (5 * x + 3, 0, 4, 1250, False),
        (9 * x**2 + 4, 0, 2, 1350, False), (8 * x**3, 1, 2, 1400, False),
        (12 * x**2 - 8 * x + 1, 0, 2, 1450, False), (3 * x**2 - 12, 0, 3, 1450, False),
        (6 * x + 4, 1, 4, 1350, False), (4 * x**3 + 2 * x, 0, 2, 1450, False),
        (15 * x**2 - 6 * x, 1, 2, 1500, False), (6 * x**2 + 10 * x, 0, 3, 1500, False),
        (3 * x**2 + 4 * x, 0, 2, 1350, True), (4 * x**3, 0, 2, 1400, True),
        (6 * x**2 - 2 * x, 1, 2, 1450, True), (9 * x**2 + 6 * x, 0, 2, 1500, True),
    ]
    for i, (F_expr, a, b, elo, is_frq) in enumerate(work_f, 1):
        W = sp.simplify(sp.integrate(F_expr, (x, a, b)))
        prompt = f"A variable force $F(x) = {sp.latex(F_expr)}$ N acts along the $x$-axis. Find the work done (in J) as a particle moves from $x = {a}$ m to $x = {b}$ m."
        expl = (
            f"Work by a 1D variable force is $W = \\int_{{{a}}}^{{{b}}} F(x)\\,dx$. "
            f"Integrating ${sp.latex(F_expr)}$ from ${a}$ to ${b}$ gives $W = {sp.latex(W)}$ J."
        )
        sk = f"mech-u3-work-int-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 3, "work-integral", elo, prompt + " Enter the exact numeric value (no units).", W, expl))
        else:
            qs.append(mcq(sk, 3, "work-integral", elo, prompt, fmt_val(W),
                          [fmt_val(F_expr.subs(x, b) - F_expr.subs(x, a)), fmt_val(F_expr.subs(x, b) * (b - a)), fmt_val(-W)], expl))

    # 3B. Force from potential energy F(x) = -dU/dx (14: hard!)
    u_funcs = [
        (2 * x**3 - 6 * x, 2, 1350), (4 * x**2 - 12 * x + 5, 3, 1350),
        (x**4 - 8 * x**2, 2, 1450), (-3 * x**2 + 15 * x, 2, 1400),
        (3 * x**3 - 9 * x**2 + 4, 1, 1450), (16 / x, 2, 1500),
        (24 / x**2, 2, 1550), (5 * x**2 - 20 * x + 1, 4, 1400),
        (2 * x**4 - 4 * x**2, 1, 1500), (6 * sp.ln(x), 3, 1550),
        (x**3 - 12 * x + 7, 3, 1450), (-2 * x**3 + 6 * x**2, 2, 1500),
        (12 / x + 3 * x, 2, 1600), (4 * x**3 - 18 * x, 2, 1550),
    ]
    for i, (U, x0, elo) in enumerate(u_funcs, 1):
        F_val = sp.simplify(-sp.diff(U, x).subs(x, x0))
        prompt = f"A particle moves in a 1D conservative potential $U(x) = {sp.latex(U)}$ J (with $x$ in m). Find the force $F_x$ (in N) at $x = {x0}$ m."
        expl = (
            f"Conservative force is the negative derivative of potential energy, $F_x = -\\frac{{dU}}{{dx}}$. "
            f"Differentiating gives $F_x(x) = {sp.latex(-sp.diff(U, x))}$, so $F_x({x0}) = {sp.latex(F_val)}$ N."
        )
        qs.append(mcq(f"mech-u3-f-from-u-{i:02d}", 3, "potential-energy", elo, prompt, fmt_val(F_val),
                      [fmt_val(-F_val), fmt_val(U.subs(x, x0)), fmt_val(F_val * 2)], expl))

    # 3C. Spring energy + instantaneous power P = dK/dt (14)
    springs = [
        (200, 2, sp.Rational(1, 2), 1350), (400, 1, sp.Rational(1, 2), 1350),
        (100, 4, 1, 1300), (300, 3, sp.Rational(1, 5), 1400),
        (800, 2, sp.Rational(1, 4), 1450), (500, 5, sp.Rational(2, 5), 1450),
        (180, 5, sp.Rational(1, 3), 1450), (320, 5, sp.Rational(1, 4), 1500),
        (450, 2, sp.Rational(1, 3), 1500), (600, 6, sp.Rational(1, 2), 1450),
        (720, 5, sp.Rational(1, 6), 1550), (900, 4, sp.Rational(1, 3), 1550),
        (250, 10, sp.Rational(2, 5), 1500), (1200, 3, sp.Rational(1, 4), 1600),
    ]
    for i, (k, m, d, elo) in enumerate(springs, 1):
        v = sp.simplify(d * sp.sqrt(sp.Rational(k, m)))
        prompt = (
            f"A block of mass $m = {m}$ kg is pressed against a horizontal spring ($k = {k}$ N/m), compressing it by $d = {sp.latex(d)}$ m, "
            f"and released on a frictionless surface. Find the block's speed (in m/s) after leaving the spring."
        )
        expl = (
            f"Conserve mechanical energy: $\\frac{{1}}{{2}}kd^2 = \\frac{{1}}{{2}}mv^2 \\implies v = d\\sqrt{{k/m}}$. "
            f"Substituting gives $v = {sp.latex(v)}$ m/s."
        )
        qs.append(mcq(f"mech-u3-spring-v-{i:02d}", 3, "energy-conservation", elo, prompt, fmt_val(v),
                      [fmt_val(v**2), fmt_val(v / 2), fmt_val(v * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Systems of Particles and Linear Momentum (44 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Center of mass of non-uniform rod lambda(x) = A * x^n on [0, L] (16: 12 mcq, 4 frq)
    # x_cm = (n+1)/(n+2) * L
    rods = [
        (1, 3, 1400, False), (1, 6, 1400, False), (1, 9, 1450, False), (1, 12, 1450, False),
        (2, 4, 1500, False), (2, 8, 1500, False), (2, 12, 1550, False), (2, 16, 1550, False),
        (3, 5, 1550, False), (3, 10, 1600, False), (3, 15, 1600, False), (4, 6, 1650, False),
        (1, 15, 1450, True), (2, 20, 1500, True), (3, 20, 1550, True), (4, 12, 1600, True),
    ]
    for i, (n, L, elo, is_frq) in enumerate(rods, 1):
        x_cm = sp.simplify(sp.integrate(x * x**n, (x, 0, L)) / sp.integrate(x**n, (x, 0, L)))
        prompt = (
            f"A thin rod of length $L = {L}$ m lies along the $x$-axis from $x = 0$ to $x = {L}$ m "
            f"with linear mass density $\\lambda(x) = c x^{{{n}}}$. Find the $x$-coordinate of its center of mass (in m)."
        )
        expl = (
            f"Compute $x_{{cm}} = \\frac{{\\int_0^L x\\lambda(x)\\,dx}}{{\\int_0^L \\lambda(x)\\,dx}} = \\frac{{{n + 1}}}{{{n + 2}}}L$. "
            f"Substituting $L = {L}$ m gives $x_{{cm}} = {sp.latex(x_cm)}$ m."
        )
        sk = f"mech-u4-com-rod-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 4, "center-of-mass", elo, prompt + " Enter the exact numeric value (no units).", x_cm, expl))
        else:
            qs.append(mcq(sk, 4, "center-of-mass", elo, prompt, fmt_val(x_cm),
                          [fmt_val(sp.Rational(L, 2)), fmt_val(sp.Rational(n * L, n + 1)), fmt_val(L - x_cm)], expl))

    # 4B. Impulse from variable force J = int F(t) dt (14)
    imp_f = [
        (6 * t**2, 0, 2, 1350), (4 * t + 3, 0, 3, 1300), (12 * t - 3 * t**2, 0, 4, 1450),
        (9 * t**2 + 2 * t, 0, 2, 1400), (6 * t - 2, 1, 4, 1350), (8 * t**3, 0, 2, 1450),
        (15 * t**2 - 6 * t, 0, 2, 1500), (3 * t**2 + 6, 1, 3, 1450),
        (10 * t - 2 * t**2, 0, 3, 1500), (4 * t**3 + 3 * t**2, 0, 2, 1500),
        (18 * t - 6 * t**2, 0, 3, 1550), (12 * t**2 + 4 * t, 1, 2, 1500),
        (6 * t**2 - 12 * t + 8, 0, 2, 1550), (20 * t - 5 * t**2, 0, 4, 1600),
    ]
    for i, (F_t, a, b, elo) in enumerate(imp_f, 1):
        J = sp.simplify(sp.integrate(F_t, (t, a, b)))
        prompt = f"A net force $F(t) = {sp.latex(F_t)}$ N acts on a particle from $t = {a}$ s to $t = {b}$ s. Find the total impulse (in N·s) delivered."
        expl = (
            f"Impulse is the time integral of net force, $J = \\int_{{{a}}}^{{{b}}} F(t)\\,dt$. "
            f"Evaluating gives $J = {sp.latex(J)}$ N·s."
        )
        qs.append(mcq(f"mech-u4-impulse-{i:02d}", 4, "impulse-momentum", elo, prompt, fmt_val(J),
                      [fmt_val(F_t.subs(t, b)), fmt_val(J / 2), fmt_val(J * 2)], expl))

    # 4C. 1D Elastic & Inelastic collisions (14: hard!)
    # Block m1 at v1 hits stationary m2 elastically -> v1_f = (m1-m2)/(m1+m2)*v1, v2_f = 2*m1/(m1+m2)*v1
    colls = [
        (2, 6, 8, "elastic_v2", 1450), (3, 5, 12, "elastic_v2", 1450),
        (4, 6, 10, "elastic_v1", 1500), (1, 3, 12, "elastic_v1", 1500),
        (5, 3, 16, "elastic_v2", 1500), (2, 8, 15, "elastic_v2", 1550),
        (3, 7, 20, "elastic_v1", 1550), (4, 12, 16, "elastic_v2", 1550),
        (2, 4, 12, "inelastic_kloss", 1500), (3, 6, 10, "inelastic_kloss", 1550),
        (4, 4, 10, "inelastic_kloss", 1450), (2, 6, 12, "inelastic_kloss", 1550),
        (5, 5, 8, "inelastic_kloss", 1500), (3, 9, 12, "inelastic_kloss", 1600),
    ]
    for i, (m1, m2, v1, mode, elo) in enumerate(colls, 1):
        if mode == "elastic_v2":
            ans = sp.Rational(2 * m1 * v1, m1 + m2)
            prompt = f"A ${m1}$ kg block moving at ${v1}$ m/s collides elastically head-on with a stationary ${m2}$ kg block. Find the speed of the ${m2}$ kg block (in m/s) after the collision."
            expl = (
                f"In a 1D elastic collision with a stationary target, $v_{{2f}} = \\frac{{2 m_1}}{{m_1 + m_2}}v_1$. "
                f"Substituting gives $v_{{2f}} = {sp.latex(ans)}$ m/s."
            )
            dists = [fmt_val(sp.Rational(m1 * v1, m1 + m2)), fmt_val(v1), fmt_val(sp.Rational(m1 * v1, m2))]
        elif mode == "elastic_v1":
            ans = sp.Rational((m1 - m2) * v1, m1 + m2)
            prompt = f"A ${m1}$ kg block moving at $+{v1}$ m/s collides elastically head-on with a stationary ${m2}$ kg block. Find the velocity of the ${m1}$ kg block (in m/s) after the collision."
            expl = (
                f"In a 1D elastic collision with a stationary target, $v_{{1f}} = \\frac{{m_1 - m_2}}{{m_1 + m_2}}v_1$. "
                f"Substituting gives $v_{{1f}} = {sp.latex(ans)}$ m/s."
            )
            dists = [fmt_val(-ans), fmt_val(sp.Rational(m1 * v1, m1 + m2)), "0"]
        else:
            vf = sp.Rational(m1 * v1, m1 + m2)
            k_loss = sp.simplify(sp.Rational(1, 2) * m1 * v1**2 - sp.Rational(1, 2) * (m1 + m2) * vf**2)
            ans = k_loss
            prompt = f"A ${m1}$ kg block moving at ${v1}$ m/s collides and sticks to a stationary ${m2}$ kg block. Find the kinetic energy lost (in J) during the collision."
            expl = (
                f"Momentum conservation gives $v_f = \\frac{{m_1 v_1}}{{m_1 + m_2}} = {sp.latex(vf)}$ m/s; subtract $K_f$ from $K_i$. "
                f"Here $\\Delta K_{{lost}} = \\frac{{1}}{{2}}({m1})({v1})^2 - \\frac{{1}}{{2}}({m1 + m2})({sp.latex(vf)})^2 = {sp.latex(ans)}$ J."
            )
            dists = [fmt_val(sp.Rational(1, 2) * (m1 + m2) * vf**2), fmt_val(sp.Rational(1, 2) * m1 * v1**2), fmt_val(ans / 2)]
        qs.append(mcq(f"mech-u4-coll-{i:02d}", 4, "collisions", elo, prompt, fmt_val(ans), dists, expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 5: Rotation (44 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []

    # 5A. Rolling without slipping down incline: a = g sin(theta) / (1 + c) (16: 12 mcq, 4 frq)
    # Shapes: solid cylinder c=1/2, solid sphere c=2/5, hoop c=1, hollow sphere c=2/3
    rolls = [
        ("solid cylinder ($I = \\frac{1}{2}MR^2$)", sp.Rational(1, 2), 30, 1400, False),
        ("solid sphere ($I = \\frac{2}{5}MR^2$)", sp.Rational(2, 5), 30, 1450, False),
        ("thin hoop ($I = MR^2$)", sp.Integer(1), 30, 1350, False),
        ("hollow sphere ($I = \\frac{2}{3}MR^2$)", sp.Rational(2, 3), 30, 1500, False),
        ("solid cylinder ($I = \\frac{1}{2}MR^2$)", sp.Rational(1, 2), 45, 1450, False),
        ("solid sphere ($I = \\frac{2}{5}MR^2$)", sp.Rational(2, 5), 45, 1500, False),
        ("thin hoop ($I = MR^2$)", sp.Integer(1), 45, 1400, False),
        ("hollow sphere ($I = \\frac{2}{3}MR^2$)", sp.Rational(2, 3), 45, 1550, False),
        ("solid cylinder ($I = \\frac{1}{2}MR^2$)", sp.Rational(1, 2), 60, 1500, False),
        ("solid sphere ($I = \\frac{2}{5}MR^2$)", sp.Rational(2, 5), 60, 1550, False),
        ("thin hoop ($I = MR^2$)", sp.Integer(1), 60, 1450, False),
        ("hollow sphere ($I = \\frac{2}{3}MR^2$)", sp.Rational(2, 3), 60, 1600, False),
        ("solid cylinder ($I = \\frac{1}{2}MR^2$)", sp.Rational(1, 2), 30, 1450, True),
        ("solid sphere ($I = \\frac{2}{5}MR^2$)", sp.Rational(2, 5), 30, 1500, True),
        ("thin hoop ($I = MR^2$)", sp.Integer(1), 30, 1400, True),
        ("hollow sphere ($I = \\frac{2}{3}MR^2$)", sp.Rational(2, 3), 30, 1550, True),
    ]
    for i, (desc, c, deg, elo, is_frq) in enumerate(rolls, 1):
        g = sp.Integer(10)
        acc = sp.simplify(g * sp.sin(sp.rad(deg)) / (1 + c))
        prompt = f"A {desc} rolls without slipping from rest down an incline of ${deg}^\\circ$. Using $g = 10\\,\\text{{m/s}}^2$, find its linear acceleration (in $\\text{{m/s}}^2$)."
        expl = (
            f"Combining $Mg\\sin\\theta - f = Ma$ and $fR = I(a/R)$ yields $a = \\frac{{g\\sin\\theta}}{{1 + I/(MR^2)}}$. "
            f"Substituting $I/(MR^2) = {sp.latex(c)}$ and $\\theta = {deg}^\\circ$ gives $a = {sp.latex(acc)}\\,\\text{{m/s}}^2$."
        )
        sk = f"mech-u5-roll-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 5, "rolling-motion", elo, prompt + " Enter the exact numeric value (no units).", acc, expl))
        else:
            qs.append(mcq(sk, 5, "rolling-motion", elo, prompt, fmt_val(acc),
                          [fmt_val(g * sp.sin(sp.rad(deg))), fmt_val(g * sp.sin(sp.rad(deg)) * c), fmt_val(acc / 2)], expl))

    # 5B. Parallel-axis theorem & angular momentum conservation (14)
    # Rod of mass M, length L pivoted at distance d from center: I = M L^2 / 12 + M d^2
    pat_cases = [
        (6, 2, sp.Rational(1, 2), 1400), (12, 2, 1, 1350), (6, 4, 1, 1450),
        (12, 3, sp.Rational(1, 2), 1450), (3, 4, 1, 1450), (9, 2, 1, 1400),
        (12, 4, 1, 1500), (6, 6, 1, 1500), (12, 6, 2, 1550), (3, 6, 2, 1550),
        (9, 4, 1, 1500), (15, 2, 1, 1450), (12, 4, 2, 1500), (18, 2, sp.Rational(1, 2), 1550),
    ]
    for i, (M, L, d, elo) in enumerate(pat_cases, 1):
        I_tot = sp.simplify(sp.Rational(M * L**2, 12) + M * d**2)
        prompt = (
            f"A uniform thin rod of mass $M = {M}$ kg and length $L = {L}$ m ($I_{{cm}} = \\frac{{1}}{{12}}ML^2$) "
            f"rotates about a perpendicular axis located $d = {sp.latex(d)}$ m from its center. "
            f"Find its moment of inertia (in $\\text{{kg}}\\cdot\\text{{m}}^2$)."
        )
        expl = (
            f"By the parallel-axis theorem, $I = I_{{cm}} + Md^2 = \\frac{{1}}{{12}}ML^2 + Md^2$. "
            f"Substituting gives $I = {sp.latex(I_tot)}\\,\\text{{kg}}\\cdot\\text{{m}}^2$."
        )
        qs.append(mcq(f"mech-u5-pat-{i:02d}", 5, "moment-of-inertia", elo, prompt, fmt_val(I_tot),
                      [fmt_val(sp.Rational(M * L**2, 12)), fmt_val(M * d**2), fmt_val(sp.Rational(M * L**2, 3))], expl))

    # 5C. Massive pulley (disk I = 1/2 M R^2) with hanging mass m: a = m*g / (m + M/2) (14: hard!)
    pulleys = [
        (2, 4, 1400), (3, 6, 1400), (4, 4, 1450), (5, 10, 1450), (2, 8, 1450),
        (3, 12, 1500), (4, 8, 1500), (6, 4, 1500), (5, 6, 1500), (8, 4, 1550),
        (3, 10, 1550), (4, 12, 1550), (6, 8, 1550), (7, 6, 1600),
    ]
    for i, (m, M, elo) in enumerate(pulleys, 1):
        g = sp.Integer(10)
        acc = sp.Rational(m * g, m + sp.Rational(M, 2))
        prompt = (
            f"A block of mass $m = {m}$ kg hangs from a light string wrapped around a uniform solid disk pulley "
            f"of mass $M = {M}$ kg ($I = \\frac{{1}}{{2}}MR^2$). Using $g = 10\\,\\text{{m/s}}^2$, find the downward acceleration of the block (in $\\text{{m/s}}^2$)."
        )
        expl = (
            f"Combine $mg - T = ma$ and $TR = (\\frac{{1}}{{2}}MR^2)(a/R)$ to get $a = \\frac{{mg}}{{m + M/2}}$. "
            f"Substituting gives $a = {sp.latex(acc)}\\,\\text{{m/s}}^2$."
        )
        qs.append(mcq(f"mech-u5-pulley-{i:02d}", 5, "rotational-dynamics", elo, prompt, fmt_val(acc),
                      [fmt_val(sp.Rational(m * g, m + M)), fmt_val(g), fmt_val(sp.Rational(M * g, m + M))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 6: Oscillations (40 questions)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []

    # 6A. SHM max speed, max accel, speed at x (24: 18 mcq, 6 frq)
    shm_cases = [
        (16, 1, 3, 1300, False), (36, 1, 2, 1350, False), (25, 1, 4, 1350, False),
        (100, 4, 2, 1400, False), (64, 4, 3, 1400, False), (144, 4, 2, 1450, False),
        (81, 1, 2, 1400, False), (49, 1, 3, 1400, False), (32, 2, 5, 1450, False),
        (50, 2, 3, 1450, False), (72, 2, 4, 1500, False), (98, 2, 2, 1500, False),
        (108, 3, 2, 1500, False), (75, 3, 4, 1500, False), (48, 3, 5, 1500, False),
        (27, 3, 6, 1550, False), (128, 2, 3, 1550, False), (162, 2, 2, 1550, False),
        (36, 4, 5, 1400, True), (64, 1, 3, 1450, True), (100, 1, 2, 1400, True),
        (144, 9, 4, 1500, True), (25, 1, 6, 1450, True), (81, 9, 5, 1500, True),
    ]
    for i, (k, m, A, elo, is_frq) in enumerate(shm_cases, 1):
        omega = sp.simplify(sp.sqrt(sp.Rational(k, m)))
        if i % 2 == 1:
            ans = sp.simplify(omega * A)
            ask = "maximum speed (in m/s)"
            expl = (
                f"In SHM, $\\omega = \\sqrt{{k/m}} = {sp.latex(omega)}$ rad/s and $v_{{max}} = \\omega A$. "
                f"Substituting gives $v_{{max}} = ({sp.latex(omega)})({A}) = {sp.latex(ans)}$ m/s."
            )
            dists = [fmt_val(omega**2 * A), fmt_val(omega), fmt_val(ans / 2)]
        else:
            ans = sp.simplify(omega**2 * A)
            ask = "maximum acceleration magnitude (in $\\text{m/s}^2$)"
            expl = (
                f"In SHM, $a_{{max}} = \\omega^2 A = (k/m)A$. "
                f"Substituting gives $a_{{max}} = ({k}/{m})({A}) = {sp.latex(ans)}\\,\\text{{m/s}}^2$."
            )
            dists = [fmt_val(omega * A), fmt_val(omega**2), fmt_val(ans / 2)]
        prompt = f"A block of mass $m = {m}$ kg attached to a horizontal spring ($k = {k}$ N/m) oscillates with amplitude $A = {A}$ m. Find its {ask}."
        sk = f"mech-u6-shm-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 6, "shm-kinematics", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 6, "shm-kinematics", elo, prompt, fmt_val(ans), dists, expl))

    # 6B. Physical pendulum angular frequency omega = sqrt(mgd / I) (16: hard AP C classic!)
    # Uniform rod of length L pivoted at one end: I = 1/3 M L^2, d = L/2 -> omega = sqrt(3g / (2L))
    pends = [
        (3, 15, 1450), (6, 15, 1500), (15, 10, 1500), (10, 15, 1500),
        (3, 10, 1450), (5, 15, 1500), (12, 10, 1550), (8, 15, 1550),
        (2, 12, 1500), (4, 12, 1550), (6, 12, 1550), (9, 12, 1600),
        (1, 6, 1450), (2, 6, 1500), (3, 6, 1550), (5, 10, 1600),
    ]
    for i, (L, g_val, elo) in enumerate(pends, 1):
        # Use g=10 and custom I/d: physical pendulum with I = c * m * d * g -> simpler: given I, m, d, g=10
        m_val = 2
        d_val = sp.Rational(L, 2)
        I_val = sp.Rational(m_val * L**2, 3)
        omega2 = sp.simplify(m_val * g_val * d_val / I_val)
        prompt = (
            f"A uniform rod of length $L = {L}$ m is pivoted at one end and oscillates with small amplitude "
            f"in a gravitational field $g = {g_val}\\,\\text{{m/s}}^2$. Find $\\omega^2$ (in $\\text{{rad}}^2/\\text{{s}}^2$)."
        )
        expl = (
            f"For a physical pendulum, $\\omega^2 = \\frac{{mgd}}{{I}}$; for a rod pivoted at one end, $d = L/2$ and $I = \\frac{{1}}{{3}}mL^2$, giving $\\omega^2 = \\frac{{3g}}{{2L}}$. "
            f"Substituting gives $\\omega^2 = {sp.latex(omega2)}\\,\\text{{rad}}^2/\\text{{s}}^2$."
        )
        qs.append(mcq(f"mech-u6-phys-pend-{i:02d}", 6, "physical-pendulum", elo, prompt, fmt_val(omega2),
                      [fmt_val(sp.Rational(g_val, L)), fmt_val(sp.Rational(2 * g_val, L)), fmt_val(sp.Rational(g_val, 2 * L))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 7: Gravitation (40 questions)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []

    # 7A. Kepler's 3rd Law & circular orbit scaling (20: 16 mcq, 4 frq)
    # T2 / T1 = (r2 / r1)^(3/2) -> pick perfect squares for r2/r1 (4, 9, 16, 25)
    keplers = [
        (4, 2, 1350, False), (4, 3, 1350, False), (4, 5, 1400, False), (4, 7, 1400, False),
        (9, 2, 1400, False), (9, 3, 1450, False), (9, 4, 1450, False), (9, 5, 1450, False),
        (16, 2, 1450, False), (16, 3, 1500, False), (16, 5, 1500, False), (25, 2, 1500, False),
        (25, 3, 1550, False), (25, 4, 1550, False), (4, 9, 1400, False), (9, 6, 1500, False),
        (4, 6, 1400, True), (9, 1, 1450, True), (16, 1, 1500, True), (25, 1, 1550, True),
    ]
    for i, (ratio, T1, elo, is_frq) in enumerate(keplers, 1):
        T2 = sp.simplify(T1 * sp.Integer(ratio) ** sp.Rational(3, 2))
        prompt = (
            f"Satellite A orbits a planet in a circle of radius $R$ with period $T_A = {T1}$ hours. "
            f"Satellite B orbits the same planet in a circle of radius ${ratio}R$. Find the period of Satellite B (in hours)."
        )
        expl = (
            f"By Kepler's Third Law, $T^2 \\propto r^3$, so $T_B = T_A (r_B/r_A)^{{3/2}}$. "
            f"Substituting gives $T_B = {T1}({ratio})^{{3/2}} = {sp.latex(T2)}$ hours."
        )
        sk = f"mech-u7-kepler-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 7, "keplers-laws", elo, prompt + " Enter the exact numeric value (no units).", T2, expl))
        else:
            qs.append(mcq(sk, 7, "keplers-laws", elo, prompt, fmt_val(T2),
                          [fmt_val(T1 * ratio), fmt_val(T1 * sp.sqrt(ratio)), fmt_val(T1 * ratio**2)], expl))

    # 7B. Shell theorem & escape/orbital speed ratios (20: hard!)
    # Inside uniform planet of radius R, g(r)/g_surface = r/R; outside (r > R), g(r)/g_surface = (R/r)^2
    grav_cases = [
        ("inside", 1, 2, 1350), ("inside", 1, 3, 1400), ("inside", 2, 3, 1400),
        ("inside", 1, 4, 1400), ("inside", 3, 4, 1450), ("inside", 2, 5, 1450),
        ("inside", 3, 5, 1450), ("inside", 4, 5, 1500), ("inside", 1, 5, 1450),
        ("inside", 5, 6, 1500),
        ("outside", 2, 1, 1350), ("outside", 3, 1, 1400), ("outside", 4, 1, 1400),
        ("outside", 5, 1, 1450), ("outside", 3, 2, 1500), ("outside", 5, 2, 1500),
        ("outside", 4, 3, 1550), ("outside", 5, 3, 1550), ("outside", 6, 1, 1450),
        ("outside", 5, 4, 1600),
    ]
    for i, (where, num, den, elo) in enumerate(grav_cases, 1):
        frac = sp.Rational(num, den)
        if where == "inside":
            ans = frac
            expl = (
                f"By the gravitational shell theorem inside a uniform sphere, $M_{{enc}} \\propto r^3$, so $g(r) = \\frac{{GM_{{enc}}}}{{r^2}} \\propto r$. "
                f"Thus $g(r)/g_0 = r/R = {sp.latex(ans)}$."
            )
            dists = [fmt_val(frac**2), fmt_val(frac**3), fmt_val(1 / frac)]
        else:
            ans = sp.simplify(1 / frac**2)
            expl = (
                f"Outside a spherical planet, gravitational field follows the inverse-square law $g(r)/g_0 = (R/r)^2$. "
                f"At $r = {sp.latex(frac)}R$, $g(r)/g_0 = {sp.latex(ans)}$."
            )
            dists = [fmt_val(1 / frac), fmt_val(frac**2), fmt_val(1 / frac**3)]
        prompt = (
            f"A uniform spherical planet of radius $R$ has surface gravitational field $g_0$. "
            f"Find the ratio $g(r)/g_0$ at distance $r = {sp.latex(frac)}R$ from the planet's center."
        )
        qs.append(mcq(f"mech-u7-shell-{i:02d}", 7, "gravitation", elo, prompt, fmt_val(ans), dists, expl))

    return qs


def main() -> None:
    questions = (
        build_unit1()
        + build_unit2()
        + build_unit3()
        + build_unit4()
        + build_unit5()
        + build_unit6()
        + build_unit7()
    )
    validate_batch(questions, expected_count=300, expected_units=7, min_hard=250)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 SymPy-verified, CED-aligned AP Physics C: Mechanics questions across all 7 units.",
        questions,
    )


if __name__ == "__main__":
    main()
