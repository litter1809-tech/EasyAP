"""Generate 200 high-Elo (1550-1750) deterministic matplotlib diagram AP questions across 10 courses."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from seed_lib import make_mcq
from ui_theme import plain_math

ROOT = Path(__file__).resolve().parents[1]
OUT_SQL = ROOT / "supabase" / "migrations" / "20261213194000_seed_visual_questions_200_hi.sql"

INK = "#0F172A"
BLUE = "#2563EB"
RED = "#DC2626"
GREEN = "#16A34A"
AMBER = "#D97706"
MUTED = "#64748B"


def _new_fig(w: float = 5.4, h: float = 3.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=140)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.tick_params(colors=INK, labelsize=9)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(INK)
        ax.spines[sp].set_linewidth(1.1)
    ax.grid(True, linestyle="--", alpha=0.35, color=MUTED)
    return fig, ax


def _save_fig(fig, course_slug: str, seed_key: str) -> str:
    rel = Path("assets") / "diagrams" / course_slug / f"{seed_key}.png"
    full = ROOT / rel
    if full.is_file() and full.stat().st_size > 1000:
        plt.close(fig)
        return rel.as_posix()
    full.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(pad=0.6)
    fig.savefig(full, facecolor="#FFFFFF", dpi=140)
    plt.close(fig)
    return rel.as_posix()


def vq(slug: str, sk: str, unit: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str, img: str) -> dict:
    assert 1550 <= elo <= 1750
    item = make_mcq(slug, sk, unit, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)
    item["image_url"] = img
    return item


def _pick3(ans: str, cands: list[str]) -> list[str]:
    out = [c for c in dict.fromkeys(cands) if c != ans]
    assert len(out) >= 3, f"Need 3 distinct distractors for {ans}, got {out}"
    return out[:3]


# ---------------------------------------------------------------------------
# 1. AP Calculus AB (20): Left & Right Riemann Sum Shaded Rectangle Plots
# ---------------------------------------------------------------------------
def build_calc_ab() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-ab"
    # 20 Riemann sum plots for f(x) = a*x^2 + c on [0, 4] with n = 4 (dx = 1)
    cases = [
        (1, 0, "right", 1550), (1, 0, "left", 1550), (1, 2, "right", 1550), (1, 2, "left", 1550),
        (2, 0, "right", 1600), (2, 0, "left", 1600), (1, 1, "right", 1600), (1, 1, "left", 1600),
        (0.5, 2, "right", 1600), (0.5, 2, "left", 1600), (1, 3, "right", 1650), (1, 3, "left", 1650),
        (2, 1, "right", 1650), (2, 1, "left", 1650), (0.5, 4, "right", 1650), (0.5, 4, "left", 1650),
        (1, 4, "right", 1700), (1, 4, "left", 1700), (1.5, 0, "right", 1750), (1.5, 0, "left", 1750),
    ]
    for i, (a, c, side, elo) in enumerate(cases, 1):
        sk = f"ab-vis3-riem-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(0, 4, 200)
        ys = a * (xs ** 2) + c
        ax.plot(xs, ys, color=INK, linewidth=2.2, label=f"f(x) = {a:g}x^2 + {c}")
        pts = [1, 2, 3, 4] if side == "right" else [0, 1, 2, 3]
        heights = [a * (p ** 2) + c for p in pts]
        lefts = [0, 1, 2, 3]
        ax.bar(lefts, heights, width=1.0, align="edge", color=BLUE, alpha=0.25, edgecolor=BLUE, linewidth=1.4)
        ax.set_xlim(0, 4.2)
        ax.set_ylim(0, max(ys) * 1.15)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("f(x)", fontweight="bold")
        ax.set_title(f"{side.capitalize()} Riemann Sum (n = 4) on [0, 4]", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        total = sum(heights)
        opp_pts = [0, 1, 2, 3] if side == "right" else [1, 2, 3, 4]
        opp_tot = sum(a * (p ** 2) + c for p in opp_pts)
        exact = round(a * (64 / 3) + 4 * c, 1)
        ans = f"{total:g}"
        dists = _pick3(ans, [f"{opp_tot:g}", f"{exact:g}", f"{total + 4:g}", f"{max(1, total - 4):g}"])
        prompt = f"The shaded rectangles above show a {side} Riemann sum with $n = 4$ equal subintervals approximating $\\int_0^4 ({a:g}x^2 + {c})\\,dx$. What is the exact value of this {side} Riemann sum?"
        expl = f"With $\\Delta x = 1$, sum $f(x_i)$ at $x = {pts}$: ${' + '.join(f'{h:g}' for h in heights)} = {total:g}$."
        qs.append(vq(slug, sk, 6, "riemann-sums-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 2. AP Calculus BC (20): Alternating / Geometric Partial Sum Convergence Plots
# ---------------------------------------------------------------------------
def build_calc_bc() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-bc"
    # 20 geometric series partial sum plots S_n -> a / (1 - r)
    cases = [
        (4, 0.5, 1550), (6, 0.5, 1550), (8, 0.5, 1550), (9, 0.25, 1600), (12, 0.25, 1600),
        (5, 0.5, 1600), (10, 0.5, 1600), (3, 0.5, 1550), (6, 0.25, 1600), (15, 0.25, 1650),
        (4, -0.5, 1650), (6, -0.5, 1650), (9, -0.5, 1650), (12, -0.5, 1700), (15, -0.5, 1700),
        (5, -0.25, 1700), (10, -0.25, 1700), (15, -0.25, 1750), (20, -0.25, 1750), (18, -0.5, 1750),
    ]
    for i, (a, r, elo) in enumerate(cases, 1):
        sk = f"bc-vis3-ser-{i:02d}"
        ns = np.arange(1, 11)
        sn = [a * (1 - r ** k) / (1 - r) for k in ns]
        lim = round(a / (1 - r), 2)
        fig, ax = _new_fig()
        ax.plot(ns, sn, color=BLUE, marker="o", linewidth=2.0, label="Partial Sums Sn")
        ax.axhline(lim, color=RED, linestyle="--", linewidth=1.6, label=f"Limit S = {lim:g}")
        ax.set_xlabel("Number of Terms n", fontweight="bold")
        ax.set_ylabel("Partial Sum Sn", fontweight="bold")
        ax.set_title(f"Geometric Series Partial Sums (a = {a}, r = {r:g})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ans = f"{lim:g}"
        dists = _pick3(ans, [f"{round(a / (1 + r), 2):g}", f"{a:g}", f"{round(lim * 2, 2):g}", f"{round(lim / 2, 2):g}"])
        prompt = f"The plot above tracks partial sums $S_n$ of the infinite geometric series $\\sum_{{k=0}}^\\infty {a}({r:g})^k$. To what exact sum $S$ does the series converge?"
        expl = f"Because $|r| = {abs(r):g} < 1$, the series converges to $S = a / (1 - r) = {a} / (1 - ({r:g})) = {lim:g}$."
        qs.append(vq(slug, sk, 10, "geometric-series-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 3. AP Physics 1 (20): Collision v1(t), v2(t) Graphs -> Mass Ratio m2 / m1
# ---------------------------------------------------------------------------
def build_phys1() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-1"
    # Before collision: m1 moves at v1i, m2 at 0. Stick together at vf -> m2/m1 = (v1i - vf)/vf
    cases = [
        (12, 4, 1550), (10, 2, 1550), (15, 5, 1550), (16, 4, 1600), (18, 6, 1600),
        (12, 3, 1600), (20, 5, 1600), (14, 7, 1550), (24, 6, 1650), (25, 5, 1650),
        (9, 3, 1600), (21, 7, 1650), (30, 5, 1700), (28, 7, 1700), (16, 8, 1550),
        (20, 4, 1650), (18, 3, 1700), (24, 4, 1700), (32, 8, 1750), (36, 6, 1750),
    ]
    for i, (v1i, vf, elo) in enumerate(cases, 1):
        sk = f"p1-vis3-col-{i:02d}"
        fig, ax = _new_fig()
        ax.plot([0, 2, 2.5, 5], [v1i, v1i, vf, vf], color=BLUE, linewidth=2.3, label="Cart 1 (m1)")
        ax.plot([0, 2, 2.5, 5], [0, 0, vf, vf], color=RED, linestyle="--", linewidth=2.3, label="Cart 2 (m2)")
        ax.set_ylim(-1, v1i + 4)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Velocity v (m/s)", fontweight="bold")
        ax.set_title("Perfectly Inelastic Collision Velocity Graph", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ratio = (v1i - vf) / vf
        ans = f"{ratio:g}"
        dists = _pick3(ans, [f"{v1i / vf:g}", f"{vf / v1i:g}", f"{ratio + 1:g}", f"{max(0.5, ratio - 1):g}", f"{ratio + 2:g}"])
        prompt = f"Cart 1 (mass $m_1$, initial velocity {v1i} m/s) collides and sticks to stationary Cart 2 (mass $m_2$), moving together at {vf} m/s as shown above. What is the mass ratio $m_2 / m_1$?"
        expl = f"By momentum conservation $m_1({v1i}) = (m_1 + m_2)({vf})$, dividing by $m_1({vf})$ gives $1 + m_2/m_1 = {v1i}/{vf}$, so $m_2/m_1 = {ratio:g}$."
        qs.append(vq(slug, sk, 5, "collision-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 4. AP Physics C: Mechanics (20): Air Drag Terminal Velocity v(t) Curves
# ---------------------------------------------------------------------------
def build_cmech() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-mech"
    # v(t) = vT (1 - e^(-bt/m)), with g = 10 -> b = m*g / vT
    cases = [
        (2, 20, 1550), (4, 20, 1550), (3, 15, 1600), (5, 25, 1600), (2, 10, 1600),
        (6, 30, 1600), (4, 40, 1650), (8, 20, 1650), (5, 10, 1650), (10, 25, 1650),
        (3, 30, 1700), (6, 15, 1700), (4, 10, 1700), (8, 40, 1700), (12, 30, 1700),
        (5, 50, 1750), (10, 20, 1750), (9, 30, 1750), (7, 35, 1750), (15, 30, 1750),
    ]
    for i, (m, vt, elo) in enumerate(cases, 1):
        sk = f"cm-vis3-drag-{i:02d}"
        tau = vt / 10.0
        ts = np.linspace(0, 5 * tau, 200)
        vs = vt * (1 - np.exp(-ts / tau))
        fig, ax = _new_fig()
        ax.plot(ts, vs, color=BLUE, linewidth=2.3)
        ax.axhline(vt, color=RED, linestyle="--", linewidth=1.5, label=f"Terminal vT = {vt} m/s")
        ax.set_ylim(0, vt * 1.2)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Downward Speed v (m/s)", fontweight="bold")
        ax.set_title("Falling Object with Linear Air Drag (F_d = -bv)", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5, loc="lower right")
        img = _save_fig(fig, slug, sk)

        b_val = round(m * 10.0 / vt, 2)
        ans = f"{b_val:g} kg/s"
        dists = _pick3(ans, [f"{round(vt / (m * 10.0), 2):g} kg/s", f"{round(m * vt, 2):g} kg/s", f"{round(b_val * 2, 2):g} kg/s", f"{round(b_val / 2, 2):g} kg/s"])
        prompt = f"A {m} kg sphere falls from rest under linear drag $F_d = -bv$, approaching terminal speed $v_T = {vt}$ m/s as shown above ($g = 10\\text{{ m/s}}^2$). What is the drag coefficient $b$?"
        expl = f"At terminal velocity, net force is zero ($mg = b v_T$), so $b = mg / v_T = ({m})(10) / {vt} = {b_val:g}$ kg/s."
        qs.append(vq(slug, sk, 2, "air-drag-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 5. AP Physics C: E&M (20): Electric Potential V(x) Graphs -> E_x = -dV/dx
# ---------------------------------------------------------------------------
def build_cem() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-em"
    cases = [
        (0, 12, 3, 1550), (16, 4, 4, 1550), (20, 0, 5, 1600), (5, 25, 4, 1600), (30, 6, 6, 1600),
        (0, 24, 6, 1600), (18, 0, 3, 1650), (4, 28, 4, 1650), (40, 10, 5, 1650), (10, 34, 6, 1650),
        (24, 0, 4, 1700), (0, 35, 5, 1700), (50, 20, 6, 1700), (12, 36, 3, 1700), (45, 0, 5, 1700),
        (8, 32, 4, 1750), (60, 12, 6, 1750), (0, 42, 7, 1750), (36, 12, 3, 1750), (15, 55, 5, 1750),
    ]
    for i, (v0, v1, x1, elo) in enumerate(cases, 1):
        sk = f"em-vis3-vx-{i:02d}"
        fig, ax = _new_fig()
        ax.plot([0, x1, x1 + 2], [v0, v1, v1], color=BLUE, linewidth=2.4)
        ax.scatter([0, x1, x1 + 2], [v0, v1, v1], color=RED, zorder=5, s=30)
        ax.set_xlim(0, x1 + 2.5)
        ax.set_ylim(0, max(v0, v1) + 8)
        ax.set_xlabel("Position x (m)", fontweight="bold")
        ax.set_ylabel("Electric Potential V (V)", fontweight="bold")
        ax.set_title("Electric Potential V(x) vs. Position", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        ex = -(v1 - v0) / x1
        ans = f"{ex:+g} V/m"
        dists = _pick3(ans, [f"{-ex:+g} V/m", f"{(v1 - v0):+g} V/m", f"{ex / 2:+g} V/m", f"{ex * 2:+g} V/m"])
        prompt = f"The electric potential $V(x)$ varies linearly from $V(0) = {v0}$ V to $V({x1}) = {v1}$ V as shown above. What is the $x$-component of the electric field $E_x$ for $0 < x < {x1}$ m?"
        expl = f"Using $E_x = -dV/dx = -({v1} - {v0}) / {x1} = {ex:+g}$ V/m (field points toward decreasing potential)."
        qs.append(vq(slug, sk, 1, "potential-gradient-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 6. AP Chemistry (20): Heating Curves -> Enthalpy of Vaporization Plateau
# ---------------------------------------------------------------------------
def build_chem() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-chemistry"
    cases = [
        (10, 50, 2, 1550), (15, 75, 2, 1550), (20, 100, 2, 1600), (10, 70, 3, 1600), (25, 115, 3, 1600),
        (12, 92, 2, 1600), (20, 140, 3, 1650), (30, 130, 2, 1650), (15, 95, 4, 1650), (20, 120, 4, 1650),
        (10, 90, 2, 1700), (30, 150, 3, 1700), (25, 145, 4, 1700), (40, 160, 3, 1700), (10, 110, 5, 1700),
        (20, 170, 5, 1750), (30, 180, 3, 1750), (25, 175, 5, 1750), (40, 200, 4, 1750), (50, 250, 5, 1750),
    ]
    for i, (q1, q2, mols, elo) in enumerate(cases, 1):
        sk = f"chem-vis3-heat-{i:02d}"
        fig, ax = _new_fig()
        qs_pts = [0, q1, q2, q2 + 30]
        ts_pts = [20, 100, 100, 140]
        ax.plot(qs_pts, ts_pts, color=RED, linewidth=2.4)
        ax.scatter([q1, q2], [100, 100], color=INK, zorder=5, s=32)
        ax.annotate(f"({q1} kJ, 100 C)", (q1, 100), textcoords="offset points", xytext=(-18, 8), fontsize=8, fontweight="bold")
        ax.annotate(f"({q2} kJ, 100 C)", (q2, 100), textcoords="offset points", xytext=(-24, -14), fontsize=8, fontweight="bold")
        ax.set_xlabel("Heat Added q (kJ)", fontweight="bold")
        ax.set_ylabel("Temperature (C)", fontweight="bold")
        ax.set_title(f"Heating Curve for {mols} mol of Liquid", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        hvap = round((q2 - q1) / mols, 1)
        ans = f"{hvap:g} kJ/mol"
        dists = _pick3(ans, [f"{q2 - q1:g} kJ/mol", f"{round(q2 / mols, 1):g} kJ/mol", f"{round(hvap * 2, 1):g} kJ/mol", f"{round(hvap / 2, 1):g} kJ/mol"])
        prompt = f"The heating curve above shows {mols} mol of a pure liquid boiling at 100 degrees C across the horizontal plateau from $q = {q1}$ kJ to $q = {q2}$ kJ. What is the molar enthalpy of vaporization $\\Delta H_{{\\text{{vap}}}}$?"
        expl = f"Plateau width is $q = {q2} - {q1} = {q2 - q1}$ kJ for {mols} mol, so $\\Delta H_{{\\text{{vap}}}} = {q2 - q1}/{mols} = {hvap:g}$ kJ/mol."
        qs.append(vq(slug, sk, 6, "heating-curve-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 7. AP Biology (20): Action Potential Phases (10) + Survivorship Curves (10)
# ---------------------------------------------------------------------------
def build_bio() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-biology"

    # 10 Action potential membrane voltage plots with marked phase
    ap_phases = [
        (1.6, -20, "Depolarization: voltage-gated Na+ channels open and Na+ rushes INTO the neuron", 1550),
        (2.4, 15, "Repolarization: voltage-gated K+ channels open and K+ flows OUT of the neuron", 1550),
        (3.3, -82, "Hyperpolarization (undershoot): K+ channels close slowly, making Vm more negative than resting", 1600),
        (0.5, -70, "Resting potential: maintained near -70 mV by the Na+/K+ pump and K+ leak channels", 1550),
        (1.2, -55, "Threshold potential (-55 mV): triggers all-or-none opening of voltage-gated Na+ channels", 1600),
        (2.0, 38, "Action potential peak: voltage-gated Na+ channels inactivate while K+ channels open", 1650),
        (1.7, 0, "Rising phase driven by rapid Na+ influx down its electrochemical gradient", 1600),
        (2.6, -15, "Falling phase driven by K+ efflux restoring negative intracellular charge", 1650),
        (3.5, -78, "Refractory undershoot preventing backward propagation of the nerve impulse", 1700),
        (1.3, -52, "Crossing threshold initiates positive feedback Na+ channel activation", 1750),
    ]
    ts = np.linspace(0, 5, 250)
    vm = -70 + 110 * np.exp(-((ts - 2.0) / 0.42) ** 2) - 18 * np.exp(-((ts - 3.3) / 0.55) ** 2)
    for i, (tx, vy, ans, elo) in enumerate(ap_phases, 1):
        sk = f"bio-vis3-ap-{i:02d}"
        fig, ax = _new_fig()
        ax.plot(ts, vm, color=BLUE, linewidth=2.3)
        ax.axhline(-70, color=MUTED, linestyle=":", linewidth=1.2, label="Resting (-70 mV)")
        ax.axhline(-55, color=AMBER, linestyle="--", linewidth=1.2, label="Threshold (-55 mV)")
        ax.scatter([tx], [vy], color=RED, zorder=6, s=55)
        ax.annotate("Point X", (tx, vy), textcoords="offset points", xytext=(8, 6), fontsize=9, fontweight="bold", color=RED)
        ax.set_ylim(-95, 55)
        ax.set_xlabel("Time (ms)", fontweight="bold")
        ax.set_ylabel("Membrane Potential (mV)", fontweight="bold")
        ax.set_title(f"Neuron Action Potential (Diagram {i})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8, loc="upper right")
        img = _save_fig(fig, slug, sk)

        dists = _pick3(ans, [
            "Voltage-gated Cl- pumps actively expel Na+ to cause depolarization",
            "ATP synthase directly depolarizes the axon membrane",
            "Passive diffusion of proteins reverses membrane polarity",
            "K+ rushes INTO the cell while Na+ rushes OUT during repolarization",
        ])
        prompt = f"In Action Potential Diagram {i} above, which physiological event is occurring at the highlighted Point X?"
        expl = f"At Point X on the membrane-potential curve: {ans}."
        qs.append(vq(slug, sk, 4, "action-potential-graphs", elo, prompt, ans, dists, expl, img))

    # 10 Survivorship curves (Type I, II, III on log scale)
    surv_cases = [
        ("I", "Type I (high juvenile survival, heavy parental care; e.g., humans and elephants)", 1550),
        ("II", "Type II (constant mortality rate at all ages; e.g., songbirds and squirrels)", 1550),
        ("III", "Type III (high early mortality, many offspring, little parental care; e.g., oysters and oaks)", 1550),
        ("I", "Type I survivorship with most mortality concentrated in old age", 1600),
        ("II", "Type II survivorship showing a straight diagonal line on a semi-log plot", 1600),
        ("III", "Type III survivorship typical of r-selected species producing thousands of gametes", 1650),
        ("I", "Type I survivorship typical of K-selected large mammals", 1650),
        ("III", "Type III survivorship where individuals surviving early life live much longer", 1700),
        ("II", "Type II survivorship indicating age-independent predation risk", 1700),
        ("I", "Type I survivorship characterized by a flat top followed by a steep late-life drop", 1750),
    ]
    age = np.linspace(0, 100, 150)
    for i, (ctype, ans, elo) in enumerate(surv_cases, 1):
        sk = f"bio-vis3-surv-{i:02d}"
        fig, ax = _new_fig()
        if ctype == "I":
            y = 1000 * (1 - (age / 105) ** 5)
        elif ctype == "II":
            y = 1000 * (10 ** (-0.025 * age))
        else:
            y = 1000 / (1 + 0.8 * age) ** 1.5
        ax.semilogy(age, np.maximum(y, 1), color=BLUE, linewidth=2.5)
        ax.set_ylim(1, 1500)
        ax.set_xlabel("Relative Age (% of Maximum Lifespan)", fontweight="bold")
        ax.set_ylabel("Survivors (log scale)", fontweight="bold")
        ax.set_title(f"Survivorship Curve (Species {i})", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        dists = _pick3(ans, [
            "Type I survivorship with high early survival" if ctype != "I" else "Type III survivorship with massive juvenile mortality",
            "Type II survivorship with constant mortality rate" if ctype != "II" else "Type I survivorship with late-life mortality",
            "Type III survivorship with high early mortality" if ctype != "III" else "Type II survivorship with constant mortality",
        ])
        prompt = f"Examine the log-scale survivorship curve for Species {i} shown above. Which survivorship type and life-history pattern does it represent?"
        expl = f"The curve shape on a log-survivor axis identifies Type {ctype}: {ans}."
        qs.append(vq(slug, sk, 8, "survivorship-curves", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 8. AP Precalculus (20): Polar Limacons r = a + b cos(theta)
# ---------------------------------------------------------------------------
def build_precalc() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-precalculus"
    cases = [
        (2, 4, "inner loop", 1550), (3, 3, "cardioid", 1550), (4, 3, "dimpled limacon", 1550), (5, 2, "convex limacon", 1600),
        (1, 3, "inner loop", 1600), (4, 4, "cardioid", 1600), (5, 3, "dimpled limacon", 1600), (6, 2, "convex limacon", 1650),
        (2, 5, "inner loop", 1650), (5, 5, "cardioid", 1650), (6, 4, "dimpled limacon", 1650), (7, 3, "convex limacon", 1700),
        (3, 5, "inner loop", 1700), (2, 2, "cardioid", 1600), (3, 2, "dimpled limacon", 1650), (8, 3, "convex limacon", 1700),
        (1, 4, "inner loop", 1700), (6, 6, "cardioid", 1700), (7, 5, "dimpled limacon", 1750), (9, 4, "convex limacon", 1750),
    ]
    for i, (a, b, shape, elo) in enumerate(cases, 1):
        sk = f"pre-vis3-lim-{i:02d}"
        fig = plt.figure(figsize=(4.4, 3.8), dpi=140)
        fig.patch.set_facecolor("#FFFFFF")
        ax = fig.add_subplot(111, projection="polar")
        ax.set_facecolor("#FFFFFF")
        th = np.linspace(0, 2 * np.pi, 500)
        ax.plot(th, a + b * np.cos(th), color=BLUE, linewidth=2.2)
        ax.set_title(f"Polar Curve r = {a} + {b} cos(theta)", fontsize=10, fontweight="bold", color=INK, pad=10)
        img = _save_fig(fig, slug, sk)

        ans = f"{shape.capitalize()}, maximum r = {a + b}"
        dists = _pick3(ans, [
            f"Cardioid, maximum r = {a + b}" if shape != "cardioid" else f"Inner loop, maximum r = {a + b}",
            f"Inner loop, maximum r = {a + b}" if shape != "inner loop" else f"Convex limacon, maximum r = {a + b}",
            f"{shape.capitalize()}, maximum r = {b}",
            f"{shape.capitalize()}, maximum r = {a}",
            f"Dimpled limacon, maximum r = {a + b}",
        ])
        prompt = f"The polar curve $r = {a} + {b}\\cos\\theta$ is graphed above. Which classification and maximum distance from the pole are correct?"
        expl = f"Comparing $a/b = {a}/{b}$ classifies the curve as a {shape}, and max radius at $\\theta = 0$ is $a + b = {a + b}$."
        qs.append(vq(slug, sk, 3, "polar-limacons", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 9. AP Microeconomics (20): Perfect Competition Profit / Shutdown Diagrams
# ---------------------------------------------------------------------------
def build_micro() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-microeconomics"
    # (price, atc_at_q, avc_at_q, q_star, elo)
    cases = [
        (20, 14, 10, 10, 1550), (25, 18, 12, 10, 1550), (16, 20, 12, 10, 1600), (8, 18, 12, 10, 1600),
        (30, 22, 15, 15, 1600), (14, 22, 16, 15, 1650), (18, 18, 12, 20, 1600), (24, 16, 10, 20, 1650),
        (10, 20, 14, 15, 1650), (22, 26, 18, 10, 1650), (28, 20, 14, 25, 1700), (12, 24, 16, 20, 1700),
        (15, 15, 10, 12, 1600), (32, 24, 18, 10, 1700), (19, 25, 15, 15, 1700), (9, 19, 13, 12, 1700),
        (26, 20, 14, 30, 1750), (17, 23, 14, 20, 1750), (11, 21, 15, 25, 1750), (35, 25, 18, 20, 1750),
    ]
    for i, (p_m, atc_v, avc_v, q_s, elo) in enumerate(cases, 1):
        sk = f"mic-vis3-pc-{i:02d}"
        fig, ax = _new_fig()
        qs_arr = np.linspace(2, q_s * 1.6, 100)
        mc = p_m + 0.8 * (qs_arr - q_s)
        atc = atc_v + 0.04 * (qs_arr - q_s) ** 2
        avc = avc_v + 0.03 * (qs_arr - q_s) ** 2
        ax.plot(qs_arr, mc, color=RED, linewidth=2.2, label="MC")
        ax.plot(qs_arr, atc, color=BLUE, linewidth=2.2, label="ATC")
        ax.plot(qs_arr, avc, color=GREEN, linestyle="--", linewidth=2.0, label="AVC")
        ax.axhline(p_m, color=INK, linewidth=2.2, label=f"P = MR = {p_m}")
        ax.scatter([q_s], [p_m], color=INK, zorder=6, s=36)
        ax.set_ylim(0, max(p_m, atc_v) + 14)
        ax.set_xlabel("Quantity (Q)", fontweight="bold")
        ax.set_ylabel("Price / Cost (dollars)", fontweight="bold")
        ax.set_title(f"Perfectly Competitive Firm (Q* = {q_s})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        if p_m > atc_v:
            prof = (p_m - atc_v) * q_s
            ans = f"Produce Q = {q_s} and earn positive economic profit of {prof} dollars"
        elif p_m == atc_v:
            ans = f"Produce Q = {q_s} and earn zero economic profit (normal profit)"
        elif p_m >= avc_v:
            loss = (atc_v - p_m) * q_s
            ans = f"Continue producing Q = {q_s} in the short run at a loss of {loss} dollars (P > AVC)"
        else:
            ans = "Shut down immediately in the short run (Q = 0) because P < AVC"

        dists = _pick3(ans, [
            "Shut down immediately in the short run (Q = 0) because P < AVC",
            f"Produce Q = {q_s} and earn zero economic profit (normal profit)",
            f"Produce Q = {q_s} and earn positive economic profit of {abs(p_m - avc_v) * q_s} dollars",
            "Raise price above market equilibrium to cover fixed costs",
        ])
        prompt = f"For the perfectly competitive firm shown above, market price is $P = {p_m}$ dollars, and at $MR = MC$ ($Q = {q_s}$), $ATC = {atc_v}$ dollars and $AVC = {avc_v}$ dollars. What is the firm's optimal short-run decision?"
        expl = f"Compare $P = {p_m}$ against $ATC = {atc_v}$ and $AVC = {avc_v}$: {ans}."
        qs.append(vq(slug, sk, 3, "perfect-competition-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 10. AP Macroeconomics (20): Loanable Funds & Foreign Exchange Market Shifts
# ---------------------------------------------------------------------------
def build_macro() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-macroeconomics"
    cases = [
        ("lf_d_right", "Government budget deficit increases demand for loanable funds; real interest rate rises (crowding out)", 1550),
        ("lf_s_right", "Higher household savings rate shifts supply of loanable funds right; real interest rate falls", 1550),
        ("lf_s_left", "Capital outflow reduces supply of loanable funds; real interest rate rises", 1600),
        ("lf_d_left", "Pessimistic business expectations reduce investment demand; real interest rate falls", 1600),
        ("lf_d_right", "Investment tax credit boosts borrowing demand; real interest rate rises and Q increases", 1650),
        ("lf_s_right", "Foreign capital inflow expands loanable funds supply; real interest rate falls and investment rises", 1650),
        ("lf_s_left", "Lower private savings contracts loanable funds supply; real interest rate rises and Q falls", 1700),
        ("lf_d_left", "Government budget surplus reduces government borrowing demand; real interest rate falls", 1700),
        ("lf_d_right", "Expansionary fiscal deficit crowds out private interest-sensitive investment via higher r", 1750),
        ("lf_s_right", "Greater supply of loanable funds lowers r and increases long-run capital formation", 1750),
        ("fx_d_right", "Higher US real interest rates attract foreign investors; demand for USD rises and USD appreciates", 1550),
        ("fx_s_right", "Rising US imports increase supply of USD on FX markets; USD depreciates", 1550),
        ("fx_d_left", "Recession abroad lowers foreign demand for US exports; demand for USD falls and USD depreciates", 1600),
        ("fx_s_left", "Lower US tourism abroad reduces supply of USD; USD appreciates", 1600),
        ("fx_d_right", "Stronger foreign preference for US goods shifts D(USD) right; USD appreciates", 1650),
        ("fx_s_right", "US investors buy more foreign bonds, shifting S(USD) right; USD depreciates", 1650),
        ("fx_d_left", "Lower US interest rates reduce foreign financial inflows; D(USD) shifts left and USD depreciates", 1700),
        ("fx_s_left", "Higher US tariffs reduce US import spending; S(USD) shifts left and USD appreciates", 1700),
        ("fx_d_right", "Appreciation of USD makes US exports more expensive, reducing net exports (XN)", 1750),
        ("fx_s_right", "Depreciation of USD makes US exports cheaper abroad, increasing net exports (XN)", 1750),
    ]
    for i, (mode, ans, elo) in enumerate(cases, 1):
        sk = f"mac-vis3-mfx-{i:02d}"
        fig, ax = _new_fig()
        q = np.linspace(10, 90, 100)
        d1 = 10 - 0.08 * q
        s1 = 2 + 0.08 * q
        is_lf = mode.startswith("lf_")
        ax.plot(q, d1, color=BLUE, linewidth=2.2, label="D1")
        ax.plot(q, s1, color=GREEN, linewidth=2.2, label="S1")
        if mode.endswith("d_right"):
            ax.plot(q, 12 - 0.08 * q, color=RED, linestyle="--", linewidth=2.2, label="D2 (shifted right)")
        elif mode.endswith("d_left"):
            ax.plot(q, 8 - 0.08 * q, color=RED, linestyle="--", linewidth=2.2, label="D2 (shifted left)")
        elif mode.endswith("s_right"):
            ax.plot(q, 0 + 0.08 * q, color=RED, linestyle="--", linewidth=2.2, label="S2 (shifted right)")
        else:
            ax.plot(q, 4 + 0.08 * q, color=RED, linestyle="--", linewidth=2.2, label="S2 (shifted left)")
        ax.set_xlim(10, 90)
        ax.set_ylim(0, 12)
        ax.set_xlabel("Quantity of Loanable Funds" if is_lf else "Quantity of US Dollars (USD)", fontweight="bold")
        ax.set_ylabel("Real Interest Rate (%)" if is_lf else "Exchange Rate (Foreign / USD)", fontweight="bold")
        ax.set_title(("Loanable Funds Market" if is_lf else "Foreign Exchange Market (USD)") + f" (Case {i})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        if is_lf:
            dists = _pick3(ans, [
                "Real interest rate falls while demand for loanable funds shifts right",
                "Supply of loanable funds shifts left, lowering the real interest rate",
                "Real interest rate stays fixed while equilibrium quantity drops to zero",
                "Federal Reserve directly shifts LRAS to match the loanable funds curve",
            ])
        else:
            dists = _pick3(ans, [
                "USD appreciates as supply of USD shifts right",
                "USD depreciates as demand for USD shifts right",
                "Exchange rate remains unchanged under floating exchange rates",
                "Both US exports and imports drop to zero",
            ])
        unit = 4 if is_lf else 6
        prompt = f"Examine {'Loanable Funds' if is_lf else 'Foreign Exchange'} Case {i} shown above. Which cause-and-effect outcome BEST matches the shift?"
        expl = f"Reading the curve shift directly: {ans}."
        qs.append(vq(slug, sk, unit, "loanable-funds-fx-graphs", elo, prompt, ans, dists, expl, img))
    return qs


def _sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def write_visual_sql(out_path: Path, questions: list[dict]) -> None:
    lines = [
        "-- Seed 200 high-Elo (1550-1750) visual diagram/graph AP questions across 10 AP courses.",
        "INSERT INTO public.questions",
        "    (seed_key, course_slug, unit_number, topic_tag, elo_rating, question_type,",
        "     prompt_md, choices_json, correct_answer, accepted_answers_json,",
        "     explanation_steps_md, sympy_verified, image_url)",
        "VALUES",
    ]
    rows = []
    for item in questions:
        c_json = f"{_sql_str(json.dumps(item['choices_json']))}::jsonb"
        rows.append(
            f"    ({_sql_str(item['seed_key'])}, {_sql_str(item['course_slug'])}, {item['unit_number']}, "
            f"{_sql_str(item['topic_tag'])}, {item['elo_rating']}, {_sql_str(item['question_type'])}, "
            f"{_sql_str(item['prompt_md'])}, {c_json}, {_sql_str(item['correct_answer'])}, NULL, "
            f"{_sql_str(item['explanation_steps_md'])}, FALSE, {_sql_str(item['image_url'])})"
        )
    lines.append(",\n".join(rows))
    lines.append("ON CONFLICT (seed_key) DO UPDATE SET image_url = EXCLUDED.image_url, prompt_md = EXCLUDED.prompt_md;")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(questions)} high-Elo visual rows)")


def main() -> None:
    questions = (
        build_calc_ab()
        + build_calc_bc()
        + build_phys1()
        + build_cmech()
        + build_cem()
        + build_chem()
        + build_bio()
        + build_precalc()
        + build_micro()
        + build_macro()
    )
    assert len(questions) == 200, f"Expected 200, got {len(questions)}"
    assert len({item["seed_key"] for item in questions}) == 200, "Duplicate seed_key"
    seen_p: dict[str, str] = {}
    dups = []
    for item in questions:
        p_txt = item["prompt_md"]
        if p_txt in seen_p:
            dups.append((seen_p[p_txt], item["seed_key"], p_txt[:60]))
        seen_p[p_txt] = item["seed_key"]
    assert not dups, f"Duplicate prompt_md: {dups}"
    for item in questions:
        assert item["elo_rating"] >= 1550, f"Expected high Elo>=1550: {item['seed_key']}"
        rendered = [plain_math(c["text"]) for c in item["choices_json"]]
        assert len(set(rendered)) == 4, f"Duplicate rendered choices: {item['seed_key']}"
        p = ROOT / item["image_url"]
        assert p.is_file() and p.stat().st_size > 1000, f"Missing PNG: {p}"
    print("VALIDATED 200 high-Elo visual questions (100% Elo 1550-1750, 200 PNGs verified on disk)")
    write_visual_sql(OUT_SQL, questions)


if __name__ == "__main__":
    main()
