"""Generate and SymPy-verify 300 original AP Physics C: E&M questions across all 5 CED units."""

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

x, r, t = sp.symbols("x r t", positive=True)
OUT_SQL = ROOT / "supabase" / "migrations" / "20261213160500_seed_ap_physics_c_em_300.sql"


def fmt_val(expr: sp.Expr | int | float) -> str:
    val = sp.simplify(sp.nsimplify(sp.sympify(expr), rational=True))
    s = str(val).replace("**", "^").replace("log(", "ln(").replace("exp(", "e^(")
    return s


def fmt_frq_accepted(expr: sp.Expr | int | float) -> list[str]:
    val = sp.simplify(sp.nsimplify(sp.sympify(expr), rational=True))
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
        # Try numeric perturbation if choice is pure number/expr without trailing units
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
        "course_slug": "ap-physics-c-em",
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
        "course_slug": "ap-physics-c-em",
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
# Unit 1: Electrostatics (60 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. E = -dV/dx (calculus electric field from potential) (15: 11 mcq, 4 frq)
    potentials = [
        (3 * x**2 - 4 * x + 5, 2, 1300, False),
        (2 * x**3 - 6 * x + 1, 1, 1350, False),
        (-4 * x**2 + 10 * x, 3, 1350, False),
        (x**3 - 3 * x**2 + 2, 2, 1400, False),
        (5 * x**2 - 20 * x + 7, 1, 1300, False),
        (4 * x**3 - 12 * x**2, 2, 1450, False),
        (-2 * x**3 + 9 * x**2 - 4, 1, 1450, False),
        (6 / x, 2, 1500, False),
        (12 / x, 3, 1500, False),
        (18 / x**2, 3, 1550, False),
        (8 * sp.ln(x), 4, 1600, False),
        (4 * x**2 - 12 * x + 3, 2, 1350, True),
        (x**3 - 9 * x, 2, 1400, True),
        (24 / x, 2, 1500, True),
        (3 * x**3 - 6 * x**2 + 5, 2, 1550, True),
    ]
    for i, (V, x0, elo, is_frq) in enumerate(potentials, 1):
        Ex = sp.simplify(-sp.diff(V, x).subs(x, x0))
        prompt = f"The electric potential along the $x$-axis is $V(x) = {sp.latex(V)}$ (in V, with $x$ in m). Find the $x$-component of the electric field $E_x$ (in V/m) at $x = {x0}$ m."
        expl = (
            f"The electric field is the negative spatial derivative of potential, $E_x = -\\frac{{dV}}{{dx}}$. "
            f"Differentiating gives $E_x(x) = {sp.latex(-sp.diff(V, x))}$, so $E_x({x0}) = {sp.latex(Ex)}$ V/m."
        )
        sk = f"em-u1-e-from-v-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "electric-potential", elo, prompt + " Enter the exact numeric value (no units).", Ex, expl))
        else:
            qs.append(make_mcq(sk, 1, "electric-potential", elo, prompt, fmt_val(Ex),
                               [fmt_val(-Ex), fmt_val(V.subs(x, x0)), fmt_val(Ex * 2)], expl))

    # 1B. Gauss's Law with non-uniform spherical charge density rho(r) = A * r^n (15: hard!)
    # Q_enc(R) = int_0^R (A r^n)(4 pi r^2 dr) = 4 pi A R^(n+3)/(n+3)
    gauss_params = [
        (1, 2, 2, 1450, False), (2, 1, 2, 1500, False), (3, 1, 2, 1550, False),
        (1, 3, 1, 1450, False), (2, 2, 3, 1550, False), (3, 2, 1, 1500, False),
        (1, 4, 2, 1500, False), (2, 3, 2, 1550, False), (4, 1, 2, 1600, False),
        (1, 5, 2, 1550, False), (2, 4, 1, 1600, False), (3, 3, 2, 1650, False),
        (1, 1, 2, 1500, True), (2, 1, 3, 1550, True), (3, 2, 2, 1600, True),
    ]
    for i, (n, A, R, elo, is_frq) in enumerate(gauss_params, 1):
        Q_enc = sp.simplify(sp.integrate(A * r**n * 4 * sp.pi * r**2, (r, 0, R)))
        # Ask for Q_enc / pi to keep clean exact numbers without pi-parsing issues, or Q_enc with pi
        prompt = (
            f"An insulating sphere of radius $R = {R}$ m has non-uniform volume charge density "
            f"$\\rho(r) = {A}r^{{{n}}}$ $\\text{{C/m}}^3$. Find the total charge $Q$ (in C) enclosed within the sphere."
        )
        expl = (
            f"Integrate $\\rho(r)$ over spherical shells $dV = 4\\pi r^2\\,dr$ from $0$ to $R$. "
            f"$Q = \\int_0^{{{R}}} ({A}r^{{{n}}})(4\\pi r^2)\\,dr = {sp.latex(Q_enc)}$ C."
        )
        sk = f"em-u1-gauss-rho-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "gauss-law", elo, prompt + " Enter the exact value in terms of pi (no units).", Q_enc, expl))
        else:
            wrong_vol = sp.simplify(A * R**n * sp.Rational(4, 3) * sp.pi * R**3)
            qs.append(make_mcq(sk, 1, "gauss-law", elo, prompt, fmt_val(Q_enc),
                               [fmt_val(wrong_vol), fmt_val(Q_enc / 4), fmt_val(Q_enc * 2)], expl))

    # 1C. Coulomb's Law zero-field point (1D) (10: hard)
    # Charges +q1 at x=0 and +q2 at x=d -> zero field at x = d * sqrt(q1) / (sqrt(q1) + sqrt(q2))
    zero_e = [
        (1, 4, 6, 1350), (1, 9, 8, 1400), (4, 9, 10, 1450), (1, 16, 10, 1450),
        (4, 25, 14, 1500), (9, 16, 14, 1500), (1, 4, 9, 1400), (9, 25, 16, 1550),
        (4, 16, 12, 1450), (1, 9, 12, 1500),
    ]
    for i, (q1, q2, d, elo) in enumerate(zero_e, 1):
        ans = sp.simplify(d * sp.sqrt(q1) / (sp.sqrt(q1) + sp.sqrt(q2)))
        prompt = (
            f"A point charge $+{q1}Q$ is fixed at $x = 0$ and a second charge $+{q2}Q$ is fixed at $x = {d}$ m. "
            f"At what $x$-coordinate between them is the net electric field zero?"
        )
        expl = (
            f"Set the field magnitudes equal: $\\frac{{k({q1}Q)}}{{x^2}} = \\frac{{k({q2}Q)}}{{({d} - x)^2}}$ and take the positive square root. "
            f"Solving gives $x = \\frac{{{d}\\sqrt{{{q1}}}}}{{\\sqrt{{{q1}}} + \\sqrt{{{q2}}}}} = {sp.latex(ans)}$ m."
        )
        qs.append(make_mcq(f"em-u1-zero-field-{i:02d}", 1, "coulombs-law", elo, prompt, fmt_val(ans),
                           [fmt_val(d - ans), fmt_val(sp.Rational(d * q1, q1 + q2)), fmt_val(sp.Rational(d, 2))], expl))

    # 1D. Work & Electric Potential Energy W = q * Delta V (10: 8 mcq, 2 frq)
    work_params = [
        (2, 10, 25, 1150, False), (-3, 15, 5, 1300, False), (4, -12, 8, 1350, False),
        (-2, -10, 20, 1400, False), (5, 40, 12, 1350, False), (-4, 8, -12, 1450, False),
        (3, -5, -25, 1400, False), (-5, -20, -4, 1500, False),
        (3, 12, 30, 1350, True), (-2, 18, 6, 1450, True),
    ]
    for i, (q, va, vb, elo, is_frq) in enumerate(work_params, 1):
        # Work done BY the electric field = -q*(Vb - Va) = q*(Va - Vb)
        W_field = sp.Integer(q * (va - vb))
        prompt = (
            f"A charge $q = {q}$ C moves from point $A$ ($V_A = {va}$ V) to point $B$ ($V_B = {vb}$ V). "
            f"Find the work done BY the electric field (in J)."
        )
        expl = (
            f"Work done by the conservative electric field is $W_E = -\\Delta U = -q(V_B - V_A) = q(V_A - V_B)$. "
            f"Substituting gives $W_E = ({q})({va} - ({vb})) = {W_field}$ J."
        )
        sk = f"em-u1-work-field-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 1, "electric-potential", elo, prompt + " Enter the exact numeric value (no units).", W_field, expl))
        else:
            qs.append(make_mcq(sk, 1, "electric-potential", elo, prompt, fmt_val(W_field),
                               [fmt_val(-W_field), fmt_val(q * (va + vb)), fmt_val(va - vb)], expl))

    # 1E. Electric potential from E(x) via integration Delta V = -int E dx (10: hard!)
    e_fields = [
        (6 * x, 1, 3, 1350),
        (3 * x**2, 0, 2, 1400),
        (4 * x - 2, 1, 4, 1400),
        (6 * x**2 - 4 * x, 0, 2, 1450),
        (-8 * x, 1, 3, 1450),
        (12 * x**2, 1, 2, 1500),
        (2 * x + 5, 0, 4, 1350),
        (9 * x**2 - 6 * x, 1, 2, 1550),
        (4 / x, 1, sp.E**2, 1600),
        (6 * x**2 + 2, 0, 3, 1500),
    ]
    for i, (E_expr, a, b, elo) in enumerate(e_fields, 1):
        dV = sp.simplify(-sp.integrate(E_expr, (x, a, b)))
        prompt = (
            f"An electric field along the $x$-axis is $E_x(x) = {sp.latex(E_expr)}$ N/C. "
            f"Find the potential difference $V({sp.latex(b)}) - V({sp.latex(a)})$ (in V)."
        )
        expl = (
            f"Potential difference is the negative line integral of the electric field, $\\Delta V = -\\int_{{{sp.latex(a)}}}^{{{sp.latex(b)}}} E_x\\,dx$. "
            f"Evaluating gives $V({sp.latex(b)}) - V({sp.latex(a)}) = {sp.latex(dV)}$ V."
        )
        qs.append(make_mcq(f"em-u1-v-from-e-{i:02d}", 1, "electric-potential", elo, prompt, fmt_val(dV),
                           [fmt_val(-dV), fmt_val(E_expr.subs(x, b) - E_expr.subs(x, a)), fmt_val(dV * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Conductors, Capacitors, and Dielectrics (60 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Concentric spherical conducting shells (induced surface charges) (12: hard AP classics!)
    shells = [
        (5, -2, 1350), (8, 3, 1400), (-4, 7, 1400), (6, -6, 1450),
        (10, -4, 1450), (-7, -3, 1500), (12, 5, 1450), (-9, 4, 1500),
        (3, -8, 1550), (15, -10, 1500), (-6, 11, 1550), (9, -14, 1600),
    ]
    for i, (q_in, q_shell, elo) in enumerate(shells, 1):
        if i % 2 == 1:
            ans = sp.Integer(-q_in)
            surf = "inner"
            expl = (
                f"Because $E = 0$ inside a conductor at equilibrium, Gauss's Law requires $q_{{inner}} = -q_{{cavity}}$. "
                f"Thus the inner surface holds ${ans}$ C."
            )
            dists = [fmt_val(q_in), fmt_val(q_in + q_shell), fmt_val(q_shell)]
        else:
            ans = sp.Integer(q_in + q_shell)
            surf = "outer"
            expl = (
                f"Charge conservation on the shell gives $q_{{outer}} = q_{{shell}} - q_{{inner}} = q_{{shell}} + q_{{cavity}}$. "
                f"Thus $q_{{outer}} = ({q_shell}) + ({q_in}) = {ans}$ C."
            )
            dists = [fmt_val(q_shell), fmt_val(-q_in), fmt_val(q_shell - q_in)]
        prompt = (
            f"A point charge $q = {q_in}$ C sits at the center of a hollow conducting spherical shell that carries net charge ${q_shell}$ C. "
            f"What is the total charge (in C) on the {surf} surface of the conducting shell?"
        )
        qs.append(make_mcq(f"em-u2-shell-{i:02d}", 2, "conductors-electrostatics", elo, prompt, fmt_val(ans), dists, expl))

    # 2B. Series & parallel capacitor networks (15: 11 mcq, 4 frq)
    # Network: C1 in series with (C2 || C3) -> C_eq = 1 / (1/C1 + 1/(C2+C3))
    cap_nets = [
        (6, 2, 4, 1250, False), (12, 3, 3, 1300, False), (10, 6, 4, 1350, False),
        (15, 5, 5, 1350, False), (8, 4, 4, 1300, False), (9, 6, 12, 1400, False),
        (12, 2, 2, 1400, False), (20, 12, 8, 1450, False), (18, 3, 6, 1450, False),
        (24, 4, 8, 1500, False), (30, 10, 5, 1500, False),
        (6, 3, 3, 1350, True), (12, 4, 8, 1400, True), (18, 6, 3, 1450, True), (20, 5, 15, 1500, True),
    ]
    for i, (c1, c2, c3, elo, is_frq) in enumerate(cap_nets, 1):
        c23 = sp.Integer(c2 + c3)
        ceq = sp.Rational(c1 * c23, c1 + c23)
        prompt = (
            f"A ${c1}\\,\\mu\\text{{F}}$ capacitor is connected in series with a parallel combination of "
            f"${c2}\\,\\mu\\text{{F}}$ and ${c3}\\,\\mu\\text{{F}}$ capacitors. Find the equivalent capacitance (in $\\mu\\text{{F}}$)."
        )
        expl = (
            f"Combine parallel capacitors by adding ($C_{{23}} = {c2} + {c3} = {c23}\\,\\mu\\text{{F}}$), then combine in series using $\\frac{{1}}{{C_{{eq}}}} = \\frac{{1}}{{C_1}} + \\frac{{1}}{{C_{{23}}}}$. "
            f"This gives $C_{{eq}} = {sp.latex(ceq)}\\,\\mu\\text{{F}}$."
        )
        sk = f"em-u2-cap-net-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 2, "capacitor-networks", elo, prompt + " Enter the exact numeric value (no units).", ceq, expl))
        else:
            qs.append(make_mcq(sk, 2, "capacitor-networks", elo, prompt, fmt_val(ceq),
                               [fmt_val(c1 + c2 + c3), fmt_val(c23), fmt_val(sp.Rational(c1 * c2, c1 + c2) + c3)], expl))

    # 2C. Energy stored & Dielectric insertion (constant V vs constant Q) (18: hard AP traps!)
    diel_cases = [
        (4, 10, 3, "connected", 1400),
        (6, 12, 2, "disconnected", 1450),
        (8, 5, 4, "connected", 1450),
        (10, 6, 5, "disconnected", 1500),
        (2, 20, 4, "connected", 1400),
        (12, 10, 3, "disconnected", 1500),
        (5, 8, 2, "connected", 1450),
        (9, 10, 3, "disconnected", 1550),
        (4, 15, 5, "connected", 1500),
        (16, 5, 4, "disconnected", 1550),
        (6, 20, 3, "connected", 1500),
        (15, 4, 5, "disconnected", 1600),
        (10, 12, 2, "connected", 1450),
        (18, 6, 3, "disconnected", 1550),
        (8, 10, 5, "connected", 1500),
        (20, 3, 4, "disconnected", 1600),
        (12, 5, 2, "connected", 1550),
        (24, 5, 6, "disconnected", 1650),
    ]
    for i, (C, V, k, mode, elo) in enumerate(diel_cases, 1):
        U0 = sp.Rational(C * V**2, 2)
        if mode == "connected":
            Uf = sp.simplify(k * U0)
            cond = "remains connected to"
            expl = (
                f"With the battery connected, $V$ stays constant while $C \\to \\kappa C$, so $U = \\frac{{1}}{{2}}CV^2$ scales by $\\kappa$. "
                f"Initial energy is ${sp.latex(U0)}$ J, so final energy is ${k}({sp.latex(U0)}) = {sp.latex(Uf)}$ J."
            )
            trap = sp.simplify(U0 / k)
        else:
            Uf = sp.simplify(U0 / k)
            cond = "is disconnected from"
            expl = (
                f"After disconnecting the battery, charge $Q$ stays constant while $C \\to \\kappa C$, so $U = \\frac{{Q^2}}{{2C}}$ decreases by a factor of $\\kappa$. "
                f"Initial energy is ${sp.latex(U0)}$ J, so final energy is ${sp.latex(U0)}/{k} = {sp.latex(Uf)}$ J."
            )
            trap = sp.simplify(k * U0)
        prompt = (
            f"A ${C}$ F capacitor is charged to ${V}$ V and then {cond} the battery. "
            f"A dielectric slab with $\\kappa = {k}$ is inserted to fill the space between the plates. "
            f"What is the final energy stored (in J)?"
        )
        qs.append(make_mcq(f"em-u2-dielectric-{i:02d}", 2, "dielectrics", elo, prompt, fmt_val(Uf),
                           [fmt_val(trap), fmt_val(U0), fmt_val(Uf * 2)], expl))

    # 2D. Charge sharing between two conducting spheres (V1 = V2) (15: 12 mcq, 3 frq)
    # Sphere 1 (R1, Q0) connected by thin wire to uncharged Sphere 2 (R2) -> Q1_f = Q0 * R1 / (R1 + R2)
    spheres = [
        (2, 6, 16, 1400, False), (3, 9, 24, 1450, False), (1, 3, 20, 1400, False),
        (2, 3, 25, 1450, False), (4, 6, 30, 1500, False), (5, 10, 45, 1500, False),
        (3, 7, 40, 1500, False), (2, 8, 50, 1550, False), (4, 12, 32, 1550, False),
        (1, 4, 35, 1500, False), (3, 5, 64, 1550, False), (5, 7, 48, 1600, False),
        (2, 4, 18, 1450, True), (3, 6, 27, 1500, True), (1, 5, 36, 1550, True),
    ]
    for i, (R1, R2, Q0, elo, is_frq) in enumerate(spheres, 1):
        Q1 = sp.Rational(Q0 * R1, R1 + R2)
        Q2 = sp.Rational(Q0 * R2, R1 + R2)
        prompt = (
            f"A conducting sphere of radius $R_1 = {R1}$ cm carrying charge $Q_0 = {Q0}\\,\\mu\\text{{C}}$ is connected "
            f"by a long thin wire to an initially uncharged conducting sphere of radius $R_2 = {R2}$ cm. "
            f"Find the final charge (in $\\mu\\text{{C}}$) on the sphere of radius $R_1$."
        )
        expl = (
            f"Connected conductors reach equal electric potential ($kQ_1/R_1 = kQ_2/R_2$), so charge splits in proportion to radius. "
            f"Thus $Q_1 = {Q0} \\cdot \\frac{{{R1}}}{{{R1} + {R2}}} = {sp.latex(Q1)}\\,\\mu\\text{{C}}$."
        )
        sk = f"em-u2-sphere-share-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 2, "conductors-electrostatics", elo, prompt + " Enter the exact numeric value (no units).", Q1, expl))
        else:
            qs.append(make_mcq(sk, 2, "conductors-electrostatics", elo, prompt, fmt_val(Q1),
                               [fmt_val(Q2), fmt_val(sp.Rational(Q0, 2)), fmt_val(sp.Rational(Q0 * R1**2, R1**2 + R2**2))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: Electric Circuits (60 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Resistor networks + terminal voltage (15: 11 mcq, 4 frq)
    # Battery emf E, internal resistance r_int, connected to R1 in series with (R2 || R3)
    circs = [
        (12, 1, 3, 4, 4, 1250, False), (24, 2, 4, 6, 12, 1350, False),
        (18, 1, 2, 6, 6, 1300, False), (30, 2, 5, 6, 12, 1400, False),
        (20, 1, 3, 12, 12, 1350, False), (36, 3, 3, 6, 12, 1450, False),
        (15, 1, 2, 4, 4, 1300, False), (40, 2, 6, 4, 4, 1400, False),
        (28, 1, 3, 6, 12, 1450, False), (48, 2, 6, 8, 8, 1450, False),
        (50, 1, 4, 10, 10, 1500, False),
        (18, 1, 2, 12, 4, 1400, True), (24, 2, 2, 8, 8, 1400, True),
        (36, 1, 5, 6, 6, 1450, True), (45, 2, 3, 12, 6, 1500, True),
    ]
    for i, (emf, ri, r1, r2, r3, elo, is_frq) in enumerate(circs, 1):
        r23 = sp.Rational(r2 * r3, r2 + r3)
        rtot = ri + r1 + r23
        curr = sp.simplify(emf / rtot)
        V_term = sp.simplify(emf - curr * ri)
        prompt = (
            f"A battery with emf $\\mathcal{{E}} = {emf}$ V and internal resistance $r = {ri}\\,\\Omega$ drives a ${r1}\\,\\Omega$ resistor "
            f"in series with a parallel pair of ${r2}\\,\\Omega$ and ${r3}\\,\\Omega$ resistors. "
            f"Find the terminal voltage across the battery (in V)."
        )
        expl = (
            f"Find total resistance $R_{{tot}} = r + R_1 + (R_2 \\parallel R_3) = {sp.latex(rtot)}\\,\\Omega$, compute $I = \\mathcal{{E}}/R_{{tot}} = {sp.latex(curr)}$ A, then apply $V_{{term}} = \\mathcal{{E}} - Ir$. "
            f"This gives $V_{{term}} = {emf} - ({sp.latex(curr)})({ri}) = {sp.latex(V_term)}$ V."
        )
        sk = f"em-u3-terminal-v-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 3, "dc-circuits", elo, prompt + " Enter the exact numeric value (no units).", V_term, expl))
        else:
            qs.append(make_mcq(sk, 3, "dc-circuits", elo, prompt, fmt_val(V_term),
                               [fmt_val(emf), fmt_val(curr), fmt_val(emf + curr * ri)], expl))

    # 3B. RC circuits: t=0 and t->infinity steady-state currents (15: hard AP classics!)
    # Battery E connected to R1 in series with (R2 || C)
    rc_limits = [
        (12, 2, 4, "zero", 1350), (12, 2, 4, "inf", 1350),
        (24, 4, 8, "zero", 1400), (24, 4, 8, "inf", 1400),
        (18, 3, 6, "zero", 1400), (18, 3, 6, "inf", 1450),
        (30, 5, 10, "zero", 1450), (30, 5, 10, "inf", 1450),
        (20, 4, 6, "zero", 1450), (20, 4, 6, "inf", 1500),
        (36, 6, 12, "zero", 1500), (36, 6, 12, "inf", 1500),
        (15, 3, 2, "zero", 1450), (15, 3, 2, "inf", 1500),
        (40, 8, 12, "inf", 1550),
    ]
    for i, (emf, r1, r2, when, elo) in enumerate(rc_limits, 1):
        if when == "zero":
            ans = sp.Rational(emf, r1)
            phrase = "immediately after the switch is closed ($t = 0^+$)"
            expl = (
                f"An uncharged capacitor acts as a short circuit at $t = 0^+$, bypassing $R_2$. "
                f"Thus the battery current is $I(0^+) = \\mathcal{{E}}/R_1 = {emf}/{r1} = {sp.latex(ans)}$ A."
            )
            trap = sp.Rational(emf, r1 + r2)
        else:
            ans = sp.Rational(emf, r1 + r2)
            phrase = "a long time after the switch is closed ($t \\to \\infty$)"
            expl = (
                f"In steady state ($t \\to \\infty$), a fully charged capacitor acts as an open circuit, forcing current through $R_1 + R_2$. "
                f"Thus $I(\\infty) = \\mathcal{{E}}/(R_1 + R_2) = {emf}/{r1 + r2} = {sp.latex(ans)}$ A."
            )
            trap = sp.Rational(emf, r1)
        prompt = (
            f"A ${emf}$ V battery is connected in series with a switch, a ${r1}\\,\\Omega$ resistor, and a parallel combination of "
            f"a ${r2}\\,\\Omega$ resistor and an initially uncharged capacitor $C$. "
            f"Find the current through the battery (in A) {phrase}."
        )
        qs.append(make_mcq(f"em-u3-rc-limit-{i:02d}", 3, "rc-circuits", elo, prompt, fmt_val(ans),
                           [fmt_val(trap), "0", fmt_val(sp.Rational(emf, r2))], expl))

    # 3C. RC time constant & exponential charging/discharging (15: 12 mcq, 3 frq)
    rc_exp = [
        (10, 2, 1, 1400, False), (20, 4, 2, 1450, False), (12, 3, 1, 1450, False),
        (30, 5, 2, 1500, False), (15, 3, 3, 1500, False), (24, 6, 1, 1450, False),
        (40, 8, 2, 1550, False), (18, 2, 3, 1550, False), (50, 5, 2, 1550, False),
        (16, 4, 1, 1450, False), (36, 9, 2, 1600, False), (28, 7, 3, 1600, False),
        (10, 5, 1, 1450, True), (20, 4, 1, 1500, True), (30, 6, 2, 1550, True),
    ]
    for i, (I0, tau, k_mult, elo, is_frq) in enumerate(rc_exp, 1):
        # Current at t = tau * ln(2) or tau * k_mult -> use t = tau * ln(2^k) so I(t) = I0 / 2^k (clean exact rational!)
        denom = 2**k_mult
        ans = sp.Rational(I0, denom)
        t_expr = tau * sp.ln(denom)
        prompt = (
            f"In a discharging RC circuit with time constant $\\tau = {tau}$ s, the initial current is $I_0 = {I0}$ A. "
            f"Find the current (in A) at $t = {sp.latex(t_expr)}$ s."
        )
        expl = (
            f"Discharging current decays exponentially as $I(t) = I_0 e^{{-t/\\tau}}$. "
            f"At $t = {tau}\\ln({denom})$, $e^{{-t/\\tau}} = 1/{denom}$, giving $I = {I0}/{denom} = {sp.latex(ans)}$ A."
        )
        sk = f"em-u3-rc-decay-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 3, "rc-circuits", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(make_mcq(sk, 3, "rc-circuits", elo, prompt, fmt_val(ans),
                               [fmt_val(I0 - ans), fmt_val(sp.Rational(I0, k_mult + 1)), fmt_val(ans / 2)], expl))

    # 3D. Non-uniform current density J(r) = A * r^n -> I = int J * 2 pi r dr (15: hard calculus!)
    j_params = [
        (1, 2, 3, 1450), (2, 1, 2, 1500), (1, 3, 2, 1450), (2, 2, 3, 1550),
        (3, 1, 2, 1550), (1, 4, 2, 1500), (2, 3, 2, 1550), (3, 2, 2, 1600),
        (1, 5, 3, 1550), (2, 4, 1, 1500), (4, 1, 2, 1600), (1, 6, 2, 1500),
        (2, 5, 2, 1600), (3, 3, 2, 1650), (1, 2, 4, 1550),
    ]
    for i, (n, A, R, elo) in enumerate(j_params, 1):
        I_tot = sp.simplify(sp.integrate(A * r**n * 2 * sp.pi * r, (r, 0, R)))
        wrong = sp.simplify(A * R**n * sp.pi * R**2)
        prompt = (
            f"A cylindrical wire of radius $R = {R}$ m carries non-uniform current density "
            f"$J(r) = {A}r^{{{n}}}$ $\\text{{A/m}}^2$. Find the total current $I$ (in A) in the wire."
        )
        expl = (
            f"Integrate $J(r)$ over concentric rings $dA = 2\\pi r\\,dr$ from $0$ to $R$. "
            f"$I = \\int_0^{{{R}}} ({A}r^{{{n}}})(2\\pi r)\\,dr = {sp.latex(I_tot)}$ A."
        )
        qs.append(make_mcq(f"em-u3-current-density-{i:02d}", 3, "current-density", elo, prompt, fmt_val(I_tot),
                           [fmt_val(wrong), fmt_val(I_tot / 2), fmt_val(I_tot * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Magnetic Fields (60 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Cyclotron radius r = mv / (qB) & velocity selector v = E/B (15: 11 mcq, 4 frq)
    cyc_params = [
        (2, 6, 3, 2, 1250, False), (4, 10, 2, 5, 1300, False), (3, 8, 2, 3, 1350, False),
        (5, 12, 4, 3, 1350, False), (6, 9, 3, 2, 1400, False), (2, 15, 5, 3, 1400, False),
        (8, 5, 4, 2, 1400, False), (4, 12, 3, 4, 1450, False), (9, 4, 2, 3, 1450, False),
        (5, 16, 4, 5, 1500, False), (6, 14, 7, 3, 1500, False),
        (3, 10, 2, 5, 1350, True), (4, 9, 3, 2, 1400, True), (5, 8, 2, 4, 1450, True), (6, 12, 4, 3, 1500, True),
    ]
    for i, (m, v, q, B, elo, is_frq) in enumerate(cyc_params, 1):
        rad = sp.Rational(m * v, q * B)
        prompt = (
            f"A particle of mass $m = {m}$ kg and charge $q = {q}$ C enters a uniform magnetic field $B = {B}$ T "
            f"perpendicularly with speed $v = {v}$ m/s. Find the radius of its circular path (in m)."
        )
        expl = (
            f"Equate magnetic Lorentz force to centripetal force: $qvB = mv^2/r \\implies r = \\frac{{mv}}{{qB}}$. "
            f"Substituting gives $r = \\frac{{({m})({v})}}{{({q})({B})}} = {sp.latex(rad)}$ m."
        )
        sk = f"em-u4-cyclotron-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 4, "magnetic-force", elo, prompt + " Enter the exact numeric value (no units).", rad, expl))
        else:
            qs.append(make_mcq(sk, 4, "magnetic-force", elo, prompt, fmt_val(rad),
                               [fmt_val(sp.Rational(q * B, m * v)), fmt_val(sp.Rational(m * v**2, q * B)), fmt_val(rad * 2)], expl))

    # 4B. Ampere's Law: coaxial cable / solid wire enclosed current ratio (15: hard!)
    # Solid wire radius R carrying uniform I: B(r) / B(R) = r/R for r < R; for J(r) = A r^n: I_enc(r)/I_tot = (r/R)^(n+2), so B(r)/B(R) = (r/R)^(n+1)
    amp_params = [
        (0, 1, 2, 1350), (0, 1, 3, 1400), (0, 2, 3, 1400), (0, 1, 4, 1450),
        (1, 1, 2, 1500), (1, 1, 3, 1550), (1, 2, 3, 1550), (1, 1, 4, 1600),
        (2, 1, 2, 1550), (2, 1, 3, 1600), (2, 2, 3, 1600), (2, 3, 4, 1650),
        (3, 1, 2, 1600), (0, 3, 4, 1450), (1, 3, 4, 1600),
    ]
    for i, (n, num, den, elo) in enumerate(amp_params, 1):
        frac = sp.Rational(num, den)
        ratio = sp.simplify(frac ** (n + 1))
        j_desc = "uniform current density" if n == 0 else f"current density $J(r) = c r^{{{n}}}$"
        prompt = (
            f"A long cylindrical wire of radius $R$ carries total current $I$ with {j_desc}. "
            f"What is the ratio $B(r)/B(R)$ at radius $r = \\frac{{{num}}}{{{den}}}R$?"
        )
        expl = (
            f"By Ampere's Law, $B(r) = \\frac{{\\mu_0 I_{{enc}}(r)}}{{2\\pi r}}$ where $I_{{enc}}(r) \\propto r^{{{n + 2}}}$, so $B(r) \\propto r^{{{n + 1}}}$. "
            f"Thus $B(r)/B(R) = ({sp.latex(frac)})^{{{n + 1}}} = {sp.latex(ratio)}$."
        )
        qs.append(make_mcq(f"em-u4-ampere-ratio-{i:02d}", 4, "amperes-law", elo, prompt, fmt_val(ratio),
                           [fmt_val(frac ** (n + 2)), fmt_val(frac), fmt_val(1 / frac)], expl))

    # 4C. Biot-Savart: circular arc & superposition of two parallel wires (15: 12 mcq, 3 frq)
    # Two parallel wires at x=0 (I1) and x=d (I2) same direction -> zero B at x = d*I1/(I1+I2)
    wire_zero = [
        (1, 3, 8, 1350, False), (2, 6, 12, 1400, False), (1, 4, 10, 1400, False),
        (3, 5, 16, 1450, False), (2, 3, 15, 1450, False), (4, 6, 20, 1450, False),
        (1, 5, 18, 1500, False), (3, 7, 20, 1500, False), (2, 8, 25, 1500, False),
        (5, 7, 24, 1550, False), (3, 9, 16, 1500, False), (4, 12, 20, 1550, False),
        (1, 2, 9, 1400, True), (2, 3, 10, 1450, True), (3, 5, 24, 1500, True),
    ]
    for i, (i1, i2, d, elo, is_frq) in enumerate(wire_zero, 1):
        ans = sp.Rational(d * i1, i1 + i2)
        prompt = (
            f"Two long parallel wires lie along $x = 0$ (current $I_1 = {i1}$ A out of page) and $x = {d}$ m "
            f"(current $I_2 = {i2}$ A out of page). At what $x$-coordinate between them is the net magnetic field zero?"
        )
        expl = (
            f"Between two parallel currents in the same direction, their fields oppose; set $\\frac{{\\mu_0 I_1}}{{2\\pi x}} = \\frac{{\\mu_0 I_2}}{{2\\pi({d} - x)}}$. "
            f"Solving gives $x = \\frac{{{d}({i1})}}{{{i1} + {i2}}} = {sp.latex(ans)}$ m."
        )
        sk = f"em-u4-two-wires-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 4, "biot-savart", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(make_mcq(sk, 4, "biot-savart", elo, prompt, fmt_val(ans),
                               [fmt_val(d - ans), fmt_val(sp.Rational(d, 2)), fmt_val(sp.Rational(d * i1, i2))], expl))

    # 4D. Magnetic torque on loop & force on wire (15)
    torques = [
        (10, 2, sp.Rational(1, 4), 4, 1300), (20, 3, sp.Rational(1, 5), 2, 1350),
        (5, 4, sp.Rational(1, 2), 3, 1350), (15, 2, sp.Rational(1, 3), 5, 1400),
        (8, 5, sp.Rational(1, 4), 6, 1400), (12, 3, sp.Rational(1, 6), 4, 1400),
        (25, 2, sp.Rational(1, 5), 3, 1450), (16, 4, sp.Rational(1, 8), 5, 1450),
        (30, 2, sp.Rational(1, 10), 4, 1450), (18, 5, sp.Rational(1, 9), 3, 1500),
        (14, 3, sp.Rational(1, 7), 6, 1500), (40, 2, sp.Rational(1, 8), 3, 1500),
        (24, 5, sp.Rational(1, 12), 4, 1550), (50, 3, sp.Rational(1, 10), 2, 1550),
        (36, 4, sp.Rational(1, 9), 5, 1600),
    ]
    for i, (N, curr, A, B, elo) in enumerate(torques, 1):
        tau_max = sp.simplify(N * curr * A * B)
        prompt = (
            f"A flat coil with $N = {N}$ turns and area $A = {sp.latex(A)}\\,\\text{{m}}^2$ carries current $I = {curr}$ A "
            f"in a uniform magnetic field $B = {B}$ T. Find the maximum magnetic torque (in N·m) on the coil."
        )
        expl = (
            f"Maximum torque occurs when the magnetic dipole moment is perpendicular to $\\vec{{B}}$, giving $\\tau_{{max}} = NIAB$. "
            f"Substituting gives $\\tau_{{max}} = ({N})({curr})({sp.latex(A)})({B}) = {sp.latex(tau_max)}$ N·m."
        )
        qs.append(make_mcq(f"em-u4-torque-{i:02d}", 4, "magnetic-torque", elo, prompt, fmt_val(tau_max),
                           [fmt_val(tau_max / N), fmt_val(tau_max / 2), fmt_val(tau_max * 2)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 5: Electromagnetism (60 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []

    # 5A. Faraday's Law: |emf| = N |dPhi/dt| with time-varying B(t) (15: 11 mcq, 4 frq)
    faraday = [
        (10, 2 * t**2 + 3 * t, 2, 1350, False),
        (5, 3 * t**2 - 4 * t + 1, 3, 1400, False),
        (8, t**3 - 2 * t, 2, 1450, False),
        (12, 4 * t**2 + t, 1, 1350, False),
        (6, 2 * t**3 + 5, 2, 1450, False),
        (15, 3 * t**2 + 2, 1, 1400, False),
        (4, 5 * t**2 - 6 * t, 3, 1450, False),
        (20, t**2 + 4 * t, 2, 1400, False),
        (10, 3 * t**3 - 5 * t**2, 2, 1550, False),
        (7, 4 * t**3 - 3 * t, 1, 1500, False),
        (9, 2 * t**2 + 5 * t + 1, 3, 1450, False),
        (10, 3 * t**2 + 2 * t, 2, 1400, True),
        (5, 2 * t**3 - 3 * t, 2, 1500, True),
        (8, 4 * t**2 - t, 3, 1450, True),
        (6, t**3 + 4 * t**2, 1, 1550, True),
    ]
    for i, (N, phi, t0, elo, is_frq) in enumerate(faraday, 1):
        emf = sp.simplify(sp.Abs(N * sp.diff(phi, t).subs(t, t0)))
        prompt = (
            f"A coil of $N = {N}$ turns experiences a magnetic flux $\\Phi_B(t) = {sp.latex(phi)}$ Wb (with $t$ in s). "
            f"Find the magnitude of the induced emf (in V) at $t = {t0}$ s."
        )
        expl = (
            f"By Faraday's Law, $|\\mathcal{{E}}| = N\\left|\\frac{{d\\Phi_B}}{{dt}}\\right|$. "
            f"Differentiating gives $\\frac{{d\\Phi_B}}{{dt}} = {sp.latex(sp.diff(phi, t))}$, so at $t = {t0}$ s, $|\\mathcal{{E}}| = {sp.latex(emf)}$ V."
        )
        sk = f"em-u5-faraday-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 5, "faradays-law", elo, prompt + " Enter the exact numeric value (no units).", emf, expl))
        else:
            qs.append(make_mcq(sk, 5, "faradays-law", elo, prompt, fmt_val(emf),
                               [fmt_val(emf / N), fmt_val(N * phi.subs(t, t0)), fmt_val(emf * 2)], expl))

    # 5B. Motional EMF & rail power/force: F = B^2 L^2 v / R (15: hard AP classics!)
    rails = [
        (2, 1, 4, 4, 1400), (3, 2, 2, 6, 1450), (2, 3, 5, 9, 1450),
        (4, 1, 3, 8, 1450), (5, 2, 2, 10, 1500), (3, 1, 6, 3, 1500),
        (2, 2, 3, 4, 1400), (4, 2, 5, 16, 1500), (6, 1, 2, 9, 1550),
        (5, 1, 4, 5, 1500), (3, 3, 2, 9, 1550), (4, 3, 2, 12, 1550),
        (2, 4, 3, 8, 1550), (5, 2, 4, 20, 1600), (6, 2, 3, 18, 1600),
    ]
    for i, (B, L, v, R, elo) in enumerate(rails, 1):
        F_mag = sp.Rational(B**2 * L**2 * v, R)
        emf = B * L * v
        prompt = (
            f"A conducting rod of length $L = {L}$ m slides at constant speed $v = {v}$ m/s along frictionless rails "
            f"connected by a resistor $R = {R}\\,\\Omega$ in a perpendicular uniform field $B = {B}$ T. "
            f"Find the external force (in N) required to maintain constant velocity."
        )
        expl = (
            f"Motional emf $\\mathcal{{E}} = BLv = {emf}$ V drives current $I = BLv/R$, creating opposing magnetic force $F = ILB = \\frac{{B^2 L^2 v}}{{R}}$. "
            f"Substituting gives $F = {sp.latex(F_mag)}$ N."
        )
        qs.append(make_mcq(f"em-u5-rails-{i:02d}", 5, "motional-emf", elo, prompt, fmt_val(F_mag),
                           [fmt_val(emf), fmt_val(sp.Rational(emf, R)), fmt_val(F_mag * v)], expl))

    # 5C. LR circuits: self-induced emf, stored energy, steady-state & t=0 (15: 12 mcq, 3 frq)
    lr_params = [
        (2, 6, 4, 1350, False), (4, 3, 5, 1400, False), (3, 8, 2, 1400, False),
        (5, 4, 6, 1450, False), (6, 5, 4, 1450, False), (2, 10, 3, 1450, False),
        (8, 3, 2, 1500, False), (4, 6, 7, 1500, False), (10, 2, 4, 1500, False),
        (3, 4, 6, 1450, False), (7, 4, 2, 1550, False), (5, 6, 4, 1550, False),
        (4, 5, 2, 1450, True), (6, 4, 3, 1500, True), (8, 5, 2, 1550, True),
    ]
    for i, (L, curr, dIdt, elo, is_frq) in enumerate(lr_params, 1):
        if i % 2 == 1:
            ans = sp.Rational(L * curr**2, 2)
            prompt = f"An inductor of inductance $L = {L}$ H carries a steady current $I = {curr}$ A. Find the magnetic energy stored in the inductor (in J)."
            expl = (
                f"Magnetic energy stored in an inductor is $U_L = \\frac{{1}}{{2}}LI^2$. "
                f"Substituting gives $U_L = \\frac{{1}}{{2}}({L})({curr})^2 = {sp.latex(ans)}$ J."
            )
            dists = [fmt_val(L * curr**2), fmt_val(L * curr), fmt_val(sp.Rational(L * curr, 2))]
        else:
            ans = sp.Integer(L * dIdt)
            prompt = f"The current through a $L = {L}$ H inductor decreases at a rate of ${dIdt}$ A/s. Find the magnitude of the self-induced emf (in V)."
            expl = (
                f"Self-induced emf magnitude is $|\\mathcal{{E}}_L| = L\\left|\\frac{{dI}}{{dt}}\\right|$. "
                f"Substituting gives $|\\mathcal{{E}}_L| = ({L})({dIdt}) = {ans}$ V."
            )
            dists = [fmt_val(sp.Rational(L, dIdt)), fmt_val(sp.Rational(dIdt, L)), fmt_val(ans * 2)]
        sk = f"em-u5-lr-{i:02d}"
        if is_frq:
            qs.append(make_frq(sk, 5, "lr-circuits", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(make_mcq(sk, 5, "lr-circuits", elo, prompt, fmt_val(ans), dists, expl))

    # 5D. LC oscillations: angular frequency omega = 1/sqrt(LC) & max current I_max = omega * Q_max (15: hard!)
    lc_params = [
        (1, sp.Rational(1, 4), 3, 1450), (1, sp.Rational(1, 9), 2, 1450),
        (1, sp.Rational(1, 16), 5, 1500), (4, sp.Rational(1, 16), 6, 1500),
        (2, sp.Rational(1, 8), 4, 1500), (4, sp.Rational(1, 36), 3, 1550),
        (9, sp.Rational(1, 36), 5, 1550), (1, sp.Rational(1, 25), 2, 1500),
        (2, sp.Rational(1, 18), 4, 1550), (3, sp.Rational(1, 12), 5, 1550),
        (4, sp.Rational(1, 64), 3, 1600), (5, sp.Rational(1, 20), 6, 1600),
        (9, sp.Rational(1, 81), 4, 1600), (1, sp.Rational(1, 36), 2, 1550),
        (2, sp.Rational(1, 32), 5, 1650),
    ]
    for i, (L, C, Qmax, elo) in enumerate(lc_params, 1):
        omega = sp.simplify(1 / sp.sqrt(L * C))
        Imax = sp.simplify(omega * Qmax)
        prompt = (
            f"An ideal LC circuit has $L = {L}$ H and $C = {sp.latex(C)}$ F. "
            f"The capacitor is initially charged to $Q_{{max}} = {Qmax}$ C and then released. "
            f"Find the maximum current $I_{{max}}$ (in A) in the circuit."
        )
        expl = (
            f"By energy conservation $\\frac{{1}}{{2}}LI_{{max}}^2 = \\frac{{Q_{{max}}^2}}{{2C}}$, so $I_{{max}} = \\frac{{Q_{{max}}}}{{\\sqrt{{LC}}}} = \\omega Q_{{max}}$. "
            f"Here $\\omega = {sp.latex(omega)}$ rad/s, giving $I_{{max}} = {sp.latex(Imax)}$ A."
        )
        qs.append(make_mcq(f"em-u5-lc-{i:02d}", 5, "lc-oscillations", elo, prompt, fmt_val(Imax),
                           [fmt_val(omega), fmt_val(Qmax / omega), fmt_val(Imax * 2)], expl))

    return qs


def validate(questions: list[dict]) -> None:
    assert len(questions) == 300, f"Expected 300 questions, got {len(questions)}"
    seed_keys = [q["seed_key"] for q in questions]
    assert len(seed_keys) == len(set(seed_keys)), "Duplicate seed_key found!"
    prompts = [q["prompt_md"] for q in questions]
    assert len(prompts) == len(set(prompts)), "Duplicate prompt_md found!"

    units = Counter(q["unit_number"] for q in questions)
    assert set(units.keys()) == set(range(1, 6)), f"Missing units: {units}"

    hard_count = sum(1 for q in questions if q["elo_rating"] >= 1350)
    assert hard_count >= 240, f"Expected >=240 hard questions (Elo>=1350), got {hard_count}"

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
                assert "000000" not in choices[i]["text"], f"Float artifact in {q['seed_key']}"
                for j in range(i + 1, 4):
                    assert not is_equivalent(choices[i]["text"], choices[j]["text"]), (
                        f"Equivalent choices in {q['seed_key']}: {choices[i]['text']} vs {choices[j]['text']}"
                    )
            for r_txt in rendered:
                assert "\\" not in r_txt, f"Raw backslash in plain_math for {q['seed_key']}: {r_txt}"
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
        "-- Seed 300 SymPy-verified, CED-aligned AP Physics C: E&M questions across all 5 units.",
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
    )
    validate(questions)
    write_sql(questions)


if __name__ == "__main__":
    main()
