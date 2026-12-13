"""Generate 120 deterministic matplotlib diagram PNGs and SQL migration for visual AP questions."""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from seed_lib import make_mcq
from ui_theme import plain_math

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "diagrams"
OUT_SQL = ROOT / "supabase" / "migrations" / "20261213191000_seed_visual_questions_120.sql"

INK = "#0F172A"
BLUE = "#2563EB"
RED = "#DC2626"
GREEN = "#16A34A"
MUTED = "#64748B"


def _new_fig(w: float = 5.4, h: float = 3.2):
    fig, ax = plt.subplots(figsize=(w, h), dpi=140)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.tick_params(colors=INK, labelsize=9)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(INK)
        ax.spines[spine].set_linewidth(1.1)
    ax.grid(True, linestyle="--", alpha=0.35, color=MUTED)
    return fig, ax


def _save_fig(fig, course_slug: str, seed_key: str) -> str:
    rel = Path("assets") / "diagrams" / course_slug / f"{seed_key}.png"
    full = ROOT / rel
    full.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(pad=0.6)
    fig.savefig(full, facecolor="#FFFFFF", dpi=140)
    plt.close(fig)
    return rel.as_posix()


def vq(
    slug: str,
    sk: str,
    unit: int,
    topic: str,
    elo: int,
    prompt: str,
    ans: str,
    dists: list[str],
    expl: str,
    image_rel: str,
) -> dict:
    item = make_mcq(slug, sk, unit, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)
    item["image_url"] = image_rel
    return item


# ---------------------------------------------------------------------------
# 1. AP Physics 1 (20)
# ---------------------------------------------------------------------------
def build_phys1() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-1"

    # 7 v(t) trapezoid displacement graphs
    vt_cases = [
        (4, 12, 6, 1450), (0, 10, 8, 1400), (6, 18, 4, 1500), (2, 14, 5, 1500),
        (8, 20, 6, 1550), (5, 15, 4, 1450), (0, 16, 5, 1450),
    ]
    for i, (v0, v1, t_end, elo) in enumerate(vt_cases, 1):
        sk = f"p1-vis-vt-{i:02d}"
        fig, ax = _new_fig()
        ax.plot([0, t_end], [v0, v1], color=BLUE, linewidth=2.4)
        ax.fill_between([0, t_end], [v0, v1], 0, color=BLUE, alpha=0.12)
        ax.scatter([0, t_end], [v0, v1], color=INK, zorder=5, s=28)
        ax.set_xlim(0, t_end + 1)
        ax.set_ylim(0, v1 + 4)
        ax.set_xlabel("Time t (s)", color=INK, fontweight="bold")
        ax.set_ylabel("Velocity v (m/s)", color=INK, fontweight="bold")
        ax.set_title("Velocity vs. Time Graph", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        dx = 0.5 * (v0 + v1) * t_end
        ans = f"{dx:g} m"
        cands = [f"{v1 * t_end:g} m", f"{(v1 - v0) / t_end:g} m", f"{dx / 2:g} m", f"{dx + v1:g} m"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The velocity-time graph above shows an object moving in a straight line from $t = 0$ s ($v = {v0}$ m/s) to $t = {t_end}$ s ($v = {v1}$ m/s). What is the object's net displacement?"
        expl = f"Displacement equals the area under the $v(t)$ graph: $\\Delta x = \\frac{{1}}{{2}}({v0} + {v1})({t_end}) = {dx:g}$ m."
        qs.append(vq(slug, sk, 1, "kinematics-graphs", elo, prompt, ans, dists, expl, img))

    # 7 F(x) work graphs (triangle + rectangle)
    fx_cases = [
        (20, 4, 8, 1450), (30, 2, 6, 1450), (15, 4, 10, 1500), (40, 3, 6, 1500),
        (25, 2, 8, 1550), (10, 6, 10, 1450), (50, 2, 4, 1550),
    ]
    for i, (fmax, x1, x2, elo) in enumerate(fx_cases, 1):
        sk = f"p1-vis-fx-{i:02d}"
        fig, ax = _new_fig()
        xs = [0, x1, x2]
        ys = [0, fmax, fmax]
        ax.plot(xs, ys, color=RED, linewidth=2.4)
        ax.fill_between(xs, ys, 0, color=RED, alpha=0.12)
        ax.scatter(xs, ys, color=INK, zorder=5, s=28)
        ax.set_xlim(0, x2 + 1)
        ax.set_ylim(0, fmax + 8)
        ax.set_xlabel("Position x (m)", color=INK, fontweight="bold")
        ax.set_ylabel("Force F (N)", color=INK, fontweight="bold")
        ax.set_title("Horizontal Force vs. Position", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        work = 0.5 * x1 * fmax + (x2 - x1) * fmax
        ans = f"{work:g} J"
        cands = [f"{fmax * x2:g} J", f"{0.5 * fmax * x2:g} J", f"{work / 2:g} J", f"{work + fmax:g} J"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"A net horizontal force acts on a block as shown in the $F(x)$ graph above (rising linearly to {fmax} N at $x = {x1}$ m, then staying constant to $x = {x2}$ m). What is the total work done?"
        expl = f"Work equals area under $F(x)$: triangle $\\frac{{1}}{{2}}({x1})({fmax})$ plus rectangle $({x2 - x1})({fmax}) = {work:g}$ J."
        qs.append(vq(slug, sk, 4, "work-graphs", elo, prompt, ans, dists, expl, img))

    # 6 SHM x(t) graphs
    shm_cases = [
        (0.20, 4.0, 1450), (0.40, 2.0, 1450), (0.30, 8.0, 1500),
        (0.50, 5.0, 1500), (0.15, 2.5, 1550), (0.25, 10.0, 1550),
    ]
    for i, (amp, period, elo) in enumerate(shm_cases, 1):
        sk = f"p1-vis-shm-{i:02d}"
        fig, ax = _new_fig()
        ts = np.linspace(0, 2 * period, 300)
        xs = amp * np.cos(2 * np.pi * ts / period)
        ax.plot(ts, xs, color=BLUE, linewidth=2.2)
        ax.axhline(0, color=INK, linewidth=0.9)
        ax.set_xlim(0, 2 * period)
        ax.set_ylim(-amp * 1.35, amp * 1.35)
        ax.set_xlabel("Time t (s)", color=INK, fontweight="bold")
        ax.set_ylabel("Position x (m)", color=INK, fontweight="bold")
        ax.set_title("Simple Harmonic Oscillator x(t)", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        freq = round(1.0 / period, 3)
        ans = f"Amplitude {amp:g} m, frequency {freq:g} Hz"
        dists = [
            f"Amplitude {2 * amp:g} m, frequency {freq:g} Hz",
            f"Amplitude {amp:g} m, frequency {period:g} Hz",
            f"Amplitude {amp:g} m, frequency {round(2 * freq, 3):g} Hz",
        ]
        prompt = f"The graph above (Trial {i}) shows position $x(t)$ for an ideal mass-spring oscillator completing two full cycles. What are its amplitude $A$ and frequency $f$?"
        expl = f"Peak displacement from equilibrium is $A = {amp:g}$ m, and one full cycle takes $T = {period:g}$ s, so $f = 1/T = {freq:g}$ Hz."
        qs.append(vq(slug, sk, 6, "shm-graphs", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 2. AP Physics C: Mechanics (15)
# ---------------------------------------------------------------------------
def build_cmech() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-mech"

    # 8 Potential energy U(x) wells -> max KE = E - U_min
    u_cases = [
        (10, 2, 1450), (14, 4, 1500), (18, 6, 1500), (12, -4, 1550),
        (20, 5, 1550), (15, -5, 1600), (8, -2, 1550), (24, 4, 1600),
    ]
    for i, (e_tot, u_min, elo) in enumerate(u_cases, 1):
        sk = f"cm-vis-ux-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(-3.5, 3.5, 300)
        ux = u_min + 2.0 * (xs ** 2)
        ax.plot(xs, ux, color=BLUE, linewidth=2.3, label="U(x)")
        ax.axhline(e_tot, color=RED, linestyle="--", linewidth=1.8, label=f"Total E = {e_tot} J")
        ax.scatter([0], [u_min], color=INK, zorder=5, s=30)
        ax.set_xlim(-3.5, 3.5)
        ax.set_ylim(min(u_min - 4, -6), e_tot + 8)
        ax.set_xlabel("Position x (m)", color=INK, fontweight="bold")
        ax.set_ylabel("Energy (J)", color=INK, fontweight="bold")
        ax.set_title("Potential Energy Well U(x)", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        kmax = e_tot - u_min
        ans = f"{kmax:g} J"
        cands = [f"{e_tot:g} J", f"{abs(u_min):g} J", f"{e_tot + abs(u_min) + 4:g} J", f"{kmax / 2:g} J"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"A particle moves conservatively in the potential energy well $U(x)$ shown above with minimum $U(0) = {u_min}$ J and constant total mechanical energy $E = {e_tot}$ J. What is the particle's maximum kinetic energy?"
        expl = f"At the stable equilibrium $x = 0$, $U$ is minimized, so $K_{{\\max}} = E - U_{{\\min}} = {e_tot} - ({u_min}) = {kmax:g}$ J."
        qs.append(vq(slug, sk, 3, "potential-energy-curves", elo, prompt, ans, dists, expl, img))

    # 7 Force-time F(t) triangular impulse pulses
    ft_cases = [
        (40, 0.5, 2.0, 1450), (60, 0.4, 3.0, 1500), (100, 0.2, 2.0, 1500), (80, 0.5, 4.0, 1550),
        (50, 0.8, 5.0, 1550), (120, 0.3, 3.0, 1600), (90, 0.4, 6.0, 1600),
    ]
    for i, (fpeak, dt, mass, elo) in enumerate(ft_cases, 1):
        sk = f"cm-vis-ft-{i:02d}"
        fig, ax = _new_fig()
        ts = [0, dt / 2, dt]
        fs = [0, fpeak, 0]
        ax.plot(ts, fs, color=GREEN, linewidth=2.4)
        ax.fill_between(ts, fs, 0, color=GREEN, alpha=0.14)
        ax.scatter(ts, fs, color=INK, zorder=5, s=28)
        ax.set_xlim(0, dt * 1.15)
        ax.set_ylim(0, fpeak * 1.2)
        ax.set_xlabel("Time t (s)", color=INK, fontweight="bold")
        ax.set_ylabel("Net Force F (N)", color=INK, fontweight="bold")
        ax.set_title("Force vs. Time Impulse Pulse", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        imp = 0.5 * fpeak * dt
        dv = round(imp / mass, 2)
        ans = f"{dv:g} m/s"
        cands = [f"{round(imp, 2):g} m/s", f"{round(2 * dv, 2):g} m/s", f"{round(dv / 2, 2):g} m/s", f"{round(fpeak / mass, 2):g} m/s"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The triangular force pulse shown above (peak {fpeak} N, duration {dt} s) acts on a {mass:g} kg object initially at rest. What is the object's speed immediately after the pulse?"
        expl = f"Impulse equals triangle area $J = \\frac{{1}}{{2}}({fpeak})({dt}) = {imp:g}$ N*s, so $\\Delta v = J/m = {imp:g}/{mass:g} = {dv:g}$ m/s."
        qs.append(vq(slug, sk, 4, "impulse-graphs", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 3. AP Physics C: E&M (15)
# ---------------------------------------------------------------------------
def build_cem() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-em"

    # 8 RC charging V(t) curves -> read tau from V(tau) = 0.632 V0
    rc_cases = [
        (10, 2.0, 1500), (12, 4.0, 1500), (20, 5.0, 1550), (15, 3.0, 1550),
        (8, 1.0, 1500), (24, 6.0, 1600), (16, 2.5, 1600), (30, 10.0, 1650),
    ]
    for i, (v0, tau, elo) in enumerate(rc_cases, 1):
        sk = f"em-vis-rc-{i:02d}"
        fig, ax = _new_fig()
        ts = np.linspace(0, 5 * tau, 300)
        vs = v0 * (1.0 - np.exp(-ts / tau))
        v_tau = v0 * (1.0 - math.exp(-1))
        ax.plot(ts, vs, color=BLUE, linewidth=2.3)
        ax.axhline(v0, color=MUTED, linestyle=":", linewidth=1.4, label=f"V0 = {v0} V")
        ax.axvline(tau, color=RED, linestyle="--", linewidth=1.3)
        ax.scatter([tau], [v_tau], color=RED, zorder=5, s=36)
        ax.annotate(f"({tau:g} ms, {v_tau:.2f} V)", (tau, v_tau), textcoords="offset points", xytext=(8, -12), fontsize=8.5, color=RED)
        ax.set_xlim(0, 5 * tau)
        ax.set_ylim(0, v0 * 1.18)
        ax.set_xlabel("Time t (ms)", color=INK, fontweight="bold")
        ax.set_ylabel("Capacitor Voltage V (V)", color=INK, fontweight="bold")
        ax.set_title("RC Circuit Capacitor Charging Curve", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8.5, loc="lower right")
        img = _save_fig(fig, slug, sk)

        ans = f"{tau:g} ms"
        dists = [f"{tau * 2:g} ms", f"{tau / 2:g} ms", f"{tau * 5:g} ms"]
        prompt = f"An uncharged capacitor in an RC circuit charges toward $V_0 = {v0}$ V as shown above, passing through $63.2\\%$ of $V_0$ at the marked point. What is the circuit's time constant $\\tau = RC$?"
        expl = f"A charging RC capacitor reaches $V_0(1 - e^{{-1}}) \\approx 0.632 V_0$ at $t = \\tau = {tau:g}$ ms."
        qs.append(vq(slug, sk, 3, "rc-circuits", elo, prompt, ans, dists, expl, img))

    # 7 Magnetic flux Phi_B(t) graphs -> Faraday EMF |dPhi/dt|
    flux_cases = [
        (0, 12, 3, 2, 1500), (10, 2, 4, 5, 1500), (0, 20, 5, 4, 1550), (18, 6, 3, 3, 1550),
        (4, 16, 2, 2, 1600), (25, 5, 4, 1, 1550), (0, 15, 3, 6, 1600),
    ]
    for i, (p0, p1, dt, n_turns, elo) in enumerate(flux_cases, 1):
        sk = f"em-vis-flux-{i:02d}"
        fig, ax = _new_fig()
        ax.plot([0, dt, dt + 2], [p0, p1, p1], color=RED, linewidth=2.4)
        ax.scatter([0, dt, dt + 2], [p0, p1, p1], color=INK, zorder=5, s=28)
        ax.set_xlim(0, dt + 2.5)
        ax.set_ylim(0, max(p0, p1) + 5)
        ax.set_xlabel("Time t (s)", color=INK, fontweight="bold")
        ax.set_ylabel("Magnetic Flux (Wb)", color=INK, fontweight="bold")
        ax.set_title("Magnetic Flux Through One Loop vs. Time", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        emf = n_turns * abs(p1 - p0) / dt
        ans = f"{emf:g} V"
        cands = [f"{abs(p1 - p0) / dt:g} V", f"{n_turns * abs(p1 - p0):g} V", f"{emf / 2:g} V", f"{emf * 2:g} V", f"{emf * 1.5:g} V"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The magnetic flux through a single turn of a {n_turns}-turn coil changes linearly from {p0} Wb to {p1} Wb over $t = 0$ to $t = {dt}$ s as shown above. What is the magnitude of the induced EMF during this interval?"
        expl = f"By Faraday's Law, $|\\mathcal{{E}}| = N |\\Delta\\Phi_B / \\Delta t| = {n_turns} \\times |{p1} - {p0}| / {dt} = {emf:g}$ V."
        qs.append(vq(slug, sk, 5, "faradays-law", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 4. AP Calculus AB (15)
# ---------------------------------------------------------------------------
def build_calc_ab() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-ab"

    # 8 Piecewise-linear f'(x) graphs -> net change f(b) - f(a) = integral of f'(x)
    fp_cases = [
        (3, 4, -2, 6, 10, 1500), (4, 3, -3, 5, 5, 1500), (2, 6, -4, 8, 8, 1550), (6, 2, -2, 6, 12, 1550),
        (5, 4, -5, 6, 0, 1550), (3, 2, -6, 4, 9, 1600), (4, 5, -2, 8, 4, 1600), (2, 4, -2, 10, 6, 1600),
    ]
    for i, (h1, x_zero, h2, x_end, f0, elo) in enumerate(fp_cases, 1):
        sk = f"ab-vis-ftc-{i:02d}"
        fig, ax = _new_fig()
        xs = [0, x_zero, x_end]
        ys = [h1, 0, h2]
        ax.plot(xs, ys, color=BLUE, linewidth=2.4)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.fill_between([0, x_zero], [h1, 0], 0, color=GREEN, alpha=0.15)
        ax.fill_between([x_zero, x_end], [0, h2], 0, color=RED, alpha=0.15)
        ax.scatter(xs, ys, color=INK, zorder=5, s=28)
        ax.set_xlim(0, x_end + 0.5)
        ax.set_ylim(h2 - 2, h1 + 2)
        ax.set_xlabel("x", color=INK, fontweight="bold")
        ax.set_ylabel("f'(x)", color=INK, fontweight="bold")
        ax.set_title("Graph of Derivative f'(x)", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        area1 = 0.5 * x_zero * h1
        area2 = 0.5 * (x_end - x_zero) * h2
        f_end = f0 + area1 + area2
        ans = f"{f_end:g}"
        cands = [f"{area1 + area2:g}", f"{f0 + area1 - area2:g}", f"{f0 + area1:g}", f"{f_end + 2:g}"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The piecewise-linear graph of $f'(x)$ is shown above from $x = 0$ to $x = {x_end}$ (crossing the $x$-axis at $x = {x_zero}$ with $f'(0) = {h1}$ and $f'({x_end}) = {h2}$). If $f(0) = {f0}$, what is $f({x_end})$?"
        expl = f"By the Fundamental Theorem of Calculus, $f({x_end}) = f(0) + \\int_0^{{{x_end}}} f'(x)\\,dx = {f0} + {area1:g} + ({area2:g}) = {f_end:g}$."
        qs.append(vq(slug, sk, 6, "ftc-graphical", elo, prompt, ans, dists, expl, img))

    # 7 Smooth cubic f'(x) = (x - r1)(x - r2) -> local max / local min identification
    ext_cases = [
        (-2, 3, 1, 1500), (-3, 1, -1, 1500), (-1, 4, 1, 1550), (0, 4, -1, 1550),
        (-2, 2, 1, 1550), (-4, 2, -1, 1600), (1, 5, 1, 1600),
    ]
    for i, (r1, r2, sgn, elo) in enumerate(ext_cases, 1):
        sk = f"ab-vis-ext-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(r1 - 1.8, r2 + 1.8, 300)
        ys = sgn * (xs - r1) * (xs - r2)
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.scatter([r1, r2], [0, 0], color=RED, zorder=5, s=36)
        ax.set_xlim(r1 - 1.8, r2 + 1.8)
        ax.set_xlabel("x", color=INK, fontweight="bold")
        ax.set_ylabel("f'(x)", color=INK, fontweight="bold")
        ax.set_title("Graph of Derivative f'(x)", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        # If sgn > 0: + to - at r1 (local max), - to + at r2 (local min). If sgn < 0: opposite.
        lmax = r1 if sgn > 0 else r2
        lmin = r2 if sgn > 0 else r1
        mid = (r1 + r2) / 2
        ans = f"x = {lmax:g}"
        dists = [f"x = {lmin:g}", f"x = {mid:g}", "No local maximum exists"]
        prompt = f"The graph of the derivative $f'(x)$ is shown above, with zeros at $x = {r1}$ and $x = {r2}$. At which $x$-value does the original function $f$ have a local MAXIMUM?"
        expl = f"$f$ has a local maximum where $f'(x)$ changes sign from positive to negative, which occurs at $x = {lmax:g}$."
        qs.append(vq(slug, sk, 5, "first-derivative-test", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 5. AP Calculus BC (15)
# ---------------------------------------------------------------------------
def build_calc_bc() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-bc"

    # 8 Polar rose curves r = a cos(n theta) / sin(n theta)
    polar_cases = [
        (3, 3, "cos", 3, 1500), (4, 2, "sin", 4, 1500), (5, 5, "sin", 5, 1550), (3, 4, "cos", 8, 1550),
        (2, 3, "sin", 3, 1500), (6, 2, "cos", 4, 1550), (4, 3, "cos", 3, 1600), (5, 4, "sin", 8, 1600),
    ]
    for i, (a, n_k, fn, petals, elo) in enumerate(polar_cases, 1):
        sk = f"bc-vis-polar-{i:02d}"
        fig = plt.figure(figsize=(4.4, 4.0), dpi=140)
        fig.patch.set_facecolor("#FFFFFF")
        ax = fig.add_subplot(111, projection="polar")
        ax.set_facecolor("#FFFFFF")
        th = np.linspace(0, 2 * np.pi, 600)
        r = a * (np.cos(n_k * th) if fn == "cos" else np.sin(n_k * th))
        ax.plot(th, r, color=BLUE, linewidth=2.2)
        ax.set_title(f"Polar Curve r = {a} {fn}({n_k} theta)", color=INK, fontsize=10, fontweight="bold", pad=12)
        img = _save_fig(fig, slug, sk)

        ans = f"{petals} petals, max radius {a}"
        cands = [
            f"{2 * petals} petals, max radius {a}",
            f"{n_k} petals, max radius {2 * a}",
            f"{petals + 2} petals, max radius {a}",
            f"{max(2, petals // 2)} petals, max radius {a}",
        ]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The polar rose curve $r = {a}\\{fn}({n_k}\\theta)$ is graphed above. How many petals does the curve have, and what is the maximum distance from the pole?"
        expl = f"For $r = a\\{fn}(n\\theta)$, odd $n$ gives $n$ petals and even $n$ gives $2n$ petals, with maximum radius $|a| = {a}$, giving {petals} petals."
        qs.append(vq(slug, sk, 9, "polar-curves", elo, prompt, ans, dists, expl, img))

    # 7 Logistic growth dP/dt vs P parabolas -> fastest growth at K/2
    log_cases = [
        (400, 1500), (600, 1500), (1000, 1550), (800, 1550), (1200, 1600), (500, 1550), (2000, 1600),
    ]
    for i, (k_cap, elo) in enumerate(log_cases, 1):
        sk = f"bc-vis-log-{i:02d}"
        fig, ax = _new_fig()
        ps = np.linspace(0, k_cap, 300)
        dpdt = 0.002 * ps * (k_cap - ps)
        ax.plot(ps, dpdt, color=BLUE, linewidth=2.3)
        ax.axvline(k_cap / 2, color=RED, linestyle="--", linewidth=1.4)
        ax.set_xlim(0, k_cap * 1.08)
        ax.set_ylim(0, dpdt.max() * 1.2)
        ax.set_xlabel("Population P", color=INK, fontweight="bold")
        ax.set_ylabel("Growth Rate dP/dt", color=INK, fontweight="bold")
        ax.set_title("Logistic Growth Rate dP/dt vs. P", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        ans = f"P = {k_cap // 2}"
        dists = [f"P = {k_cap}", f"P = {k_cap // 4}", "P = 0"]
        prompt = f"The parabola above plots $dP/dt$ against population $P$ for a logistic differential equation with carrying capacity $K = {k_cap}$. At what population $P$ is the population growing fastest?"
        expl = f"A logistic curve has its inflection point (maximum $dP/dt$) at half the carrying capacity: $P = K/2 = {k_cap}/2 = {k_cap // 2}$."
        qs.append(vq(slug, sk, 7, "logistic-growth", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 6. AP Microeconomics (15)
# ---------------------------------------------------------------------------
def build_micro() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-microeconomics"

    # 8 Supply & Demand equilibrium + shaded Consumer Surplus
    sd_cases = [
        (100, 20, 40, 1450), (80, 20, 30, 1450), (120, 40, 50, 1500), (60, 10, 20, 1500),
        (90, 30, 40, 1550), (110, 30, 25, 1550), (140, 60, 40, 1600), (70, 30, 50, 1550),
    ]
    for i, (p_max, p_eq, q_eq, elo) in enumerate(sd_cases, 1):
        sk = f"mic-vis-cs-{i:02d}"
        fig, ax = _new_fig()
        qs_arr = np.linspace(0, q_eq * 1.4, 100)
        slope_d = (p_max - p_eq) / q_eq
        pd = p_max - slope_d * qs_arr
        ps = (p_eq / q_eq) * qs_arr
        ax.plot(qs_arr, pd, color=BLUE, linewidth=2.3, label="Demand (D)")
        ax.plot(qs_arr, ps, color=RED, linewidth=2.3, label="Supply (S)")
        ax.fill_between([0, q_eq], [p_max, p_eq], p_eq, color=BLUE, alpha=0.14, label="Consumer Surplus")
        ax.scatter([q_eq], [p_eq], color=INK, zorder=5, s=34)
        ax.set_xlim(0, q_eq * 1.4)
        ax.set_ylim(0, p_max * 1.12)
        ax.set_xlabel("Quantity (Q)", color=INK, fontweight="bold")
        ax.set_ylabel("Price (dollars)", color=INK, fontweight="bold")
        ax.set_title("Competitive Market Equilibrium", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        cs = 0.5 * (p_max - p_eq) * q_eq
        ans = f"{cs:g} dollars"
        cands = [f"{(p_max - p_eq) * q_eq:g} dollars", f"{0.5 * p_eq * q_eq:g} dollars", f"{p_eq * q_eq:g} dollars", f"{cs / 2:g} dollars", f"{cs * 1.5:g} dollars"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"In the competitive market shown above, demand intercepts the price axis at {p_max} dollars, and equilibrium occurs at $P^* = {p_eq}$ dollars and $Q^* = {q_eq}$ units. What is the shaded consumer surplus?"
        expl = f"Consumer surplus is the triangle above $P^*$ and below Demand: $\\frac{{1}}{{2}}({p_max} - {p_eq})({q_eq}) = {cs:g}$ dollars."
        qs.append(vq(slug, sk, 2, "consumer-surplus", elo, prompt, ans, dists, expl, img))

    # 7 Monopoly D, MR, MC diagrams -> profit-maximizing Q and P
    mon_cases = [
        (100, 20, 20, 60, 1550), (120, 40, 20, 80, 1550), (80, 20, 15, 50, 1550),
        (90, 30, 15, 60, 1600), (140, 20, 30, 80, 1600), (100, 40, 15, 70, 1600), (160, 40, 30, 100, 1650),
    ]
    for i, (p_int, mc_c, q_m, p_m, elo) in enumerate(mon_cases, 1):
        sk = f"mic-vis-mon-{i:02d}"
        fig, ax = _new_fig()
        slope = (p_int - p_m) / q_m
        q_max = p_int / slope
        qs_arr = np.linspace(0, q_max, 100)
        ax.plot(qs_arr, p_int - slope * qs_arr, color=BLUE, linewidth=2.2, label="Demand (D)")
        ax.plot(qs_arr, p_int - 2 * slope * qs_arr, color=RED, linestyle="--", linewidth=2.0, label="MR")
        ax.axhline(mc_c, color=GREEN, linewidth=2.2, label=f"MC = ATC = {mc_c}")
        ax.plot([q_m, q_m], [0, p_m], color=MUTED, linestyle=":", linewidth=1.4)
        ax.scatter([q_m, q_m], [mc_c, p_m], color=INK, zorder=5, s=30)
        ax.set_xlim(0, q_max)
        ax.set_ylim(0, p_int * 1.1)
        ax.set_xlabel("Quantity (Q)", color=INK, fontweight="bold")
        ax.set_ylabel("Price / Cost (dollars)", color=INK, fontweight="bold")
        ax.set_title("Unregulated Single-Price Monopoly", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        profit = (p_m - mc_c) * q_m
        ans = f"{profit:g} dollars"
        cands = [f"{p_m * q_m:g} dollars", f"{mc_c * q_m:g} dollars", f"{0.5 * profit:g} dollars", f"{2 * profit:g} dollars", f"{1.5 * profit:g} dollars"]
        dists = [c for c in dict.fromkeys(cands) if c != ans][:3]
        prompt = f"The single-price monopoly shown above has constant $MC = ATC = {mc_c}$ dollars, sets $MR = MC$ at $Q = {q_m}$ units, and charges $P = {p_m}$ dollars off the demand curve. What is its economic profit?"
        expl = f"Economic profit equals $(P - ATC) \\times Q = ({p_m} - {mc_c})({q_m}) = {profit:g}$ dollars."
        qs.append(vq(slug, sk, 4, "monopoly-graphs", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 7. AP Macroeconomics (15)
# ---------------------------------------------------------------------------
def build_macro() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-macroeconomics"

    # 8 AD-SRAS-LRAS recessionary vs inflationary gap diagrams
    gap_cases = [
        ("recessionary", 70, 100, "Increase government spending or cut taxes (expansionary fiscal policy)",
         ["Raise the discount rate", "Increase income taxes", "Sell government bonds"], 1450),
        ("inflationary", 130, 100, "Sell government bonds or raise interest rates (contractionary monetary policy)",
         ["Cut personal income taxes", "Buy government bonds", "Increase transfer payments"], 1450),
        ("recessionary", 80, 100, "Open-market purchase of government bonds by the central bank",
         ["Open-market sale of bonds", "Decrease government spending", "Raise the reserve requirement"], 1500),
        ("inflationary", 125, 100, "Decrease government spending or raise taxes (contractionary fiscal policy)",
         ["Lower the policy interest rate", "Increase government infrastructure spending", "Cut corporate tax rates"], 1500),
        ("recessionary", 75, 100, "In the long run with no policy action, nominal wages fall and SRAS shifts right",
         ["LRAS shifts left to meet equilibrium", "SRAS shifts left as wages rise", "AD shifts left automatically"], 1550),
        ("inflationary", 120, 100, "In the long run with no policy action, nominal wages rise and SRAS shifts left",
         ["SRAS shifts right as wages fall", "AD shifts right automatically", "LRAS shifts right to erase inflation"], 1550),
        ("recessionary", 65, 100, "Actual unemployment exceeds the natural rate of unemployment",
         ["Actual unemployment is below the natural rate", "The economy has zero frictional unemployment", "Real GDP exceeds full-employment output"], 1500),
        ("inflationary", 135, 100, "Actual unemployment is temporarily below the natural rate of unemployment",
         ["Actual unemployment exceeds the natural rate", "Cyclical unemployment is very high", "Price level is falling rapidly"], 1550),
    ]
    for i, (gtype, y_eq, y_f, ans, dists, elo) in enumerate(gap_cases, 1):
        sk = f"mac-vis-adas-{i:02d}"
        fig, ax = _new_fig()
        ys = np.linspace(30, 170, 100)
        p_eq = 100
        ad = p_eq - 0.8 * (ys - y_eq)
        sras = p_eq + 0.8 * (ys - y_eq)
        ax.plot(ys, ad, color=BLUE, linewidth=2.3, label="AD")
        ax.plot(ys, sras, color=RED, linewidth=2.3, label="SRAS")
        ax.axvline(y_f, color=GREEN, linewidth=2.4, label=f"LRAS (Yf = {y_f})")
        ax.scatter([y_eq], [p_eq], color=INK, zorder=5, s=36)
        ax.annotate(f"Y1 = {y_eq}", (y_eq, p_eq), textcoords="offset points", xytext=(6, -14), fontsize=8.5, fontweight="bold")
        ax.set_xlim(30, 170)
        ax.set_ylim(40, 160)
        ax.set_xlabel("Real GDP (Y)", color=INK, fontweight="bold")
        ax.set_ylabel("Price Level (PL)", color=INK, fontweight="bold")
        ax.set_title("AD-SRAS-LRAS Short-Run Equilibrium", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        prompt = f"The AD-AS diagram above shows short-run equilibrium at $Y_1 = {y_eq}$ relative to full-employment output $Y_f = {y_f}$ (a {gtype} gap). Which statement or policy response is CORRECT?"
        expl = f"Because $Y_1 = {y_eq}$ is {'below' if y_eq < y_f else 'above'} $Y_f = {y_f}$, the economy has a {gtype} gap: {ans}."
        qs.append(vq(slug, sk, 3, "ad-as-graphs", elo, prompt, ans, dists, expl, img))

    # 7 Phillips Curve diagrams
    pc_cases = [
        ("right", "SRAS shifted left (negative supply shock / stagflation)",
         ["AD shifted right", "AD shifted left", "Expansionary monetary policy"], 1550),
        ("left", "SRAS shifted right (favorable supply shock or lower expected inflation)",
         ["AD shifted right", "Negative oil price shock", "Higher expected inflation"], 1550),
        ("up_along", "Movement UP and LEFT along SRPC caused by an increase in Aggregate Demand",
         ["Rightward shift of SRPC", "Decrease in Aggregate Demand", "Leftward shift of LRPC"], 1500),
        ("down_along", "Movement DOWN and RIGHT along SRPC caused by a decrease in Aggregate Demand",
         ["Rightward shift of SRPC", "Increase in Aggregate Demand", "Rightward shift of LRPC"], 1500),
        ("right", "Both inflation and unemployment rise simultaneously (stagflation)",
         ["Inflation falls while unemployment falls", "Output expands above Yf", "Natural rate drops to zero"], 1550),
        ("left", "Both inflation and unemployment decrease together",
         ["Stagflation worsens", "Only unemployment rises", "AD shifted vertically"], 1550),
        ("up_along", "Short-run tradeoff: lower unemployment accompanied by higher inflation",
         ["Higher unemployment and higher inflation", "Zero tradeoff in the short run", "Permanent drop in natural unemployment"], 1500),
    ]
    for i, (mode, ans, dists, elo) in enumerate(pc_cases, 1):
        sk = f"mac-vis-pc-{i:02d}"
        fig, ax = _new_fig()
        u = np.linspace(2.0, 9.5, 120)
        pi1 = 18.0 / u
        ax.plot(u, pi1, color=BLUE, linewidth=2.3, label="SRPC1")
        ax.axvline(5.0, color=GREEN, linewidth=2.2, label="LRPC (NRU = 5%)")
        if mode == "right":
            ax.plot(u, 26.0 / u, color=RED, linestyle="--", linewidth=2.2, label="SRPC2 (shifted right)")
        elif mode == "left":
            ax.plot(u, 11.0 / u, color=RED, linestyle="--", linewidth=2.2, label="SRPC2 (shifted left)")
        elif mode == "up_along":
            ax.scatter([5.0, 3.0], [18 / 5.0, 18 / 3.0], color=RED, zorder=5, s=40)
            ax.annotate("A -> B", (3.2, 6.2), color=RED, fontweight="bold", fontsize=9)
        else:
            ax.scatter([5.0, 7.5], [18 / 5.0, 18 / 7.5], color=RED, zorder=5, s=40)
            ax.annotate("A -> B", (7.0, 3.0), color=RED, fontweight="bold", fontsize=9)
        ax.set_xlim(1.5, 10)
        ax.set_ylim(0, 12)
        ax.set_xlabel("Unemployment Rate (%)", color=INK, fontweight="bold")
        ax.set_ylabel("Inflation Rate (%)", color=INK, fontweight="bold")
        ax.set_title("Phillips Curve Analysis", color=INK, fontsize=10, fontweight="bold")
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        prompt = f"Examine Phillips Curve Scenario {i} shown above. Which economic event or outcome BEST matches the change illustrated?"
        expl = f"AD shifts cause movements ALONG the SRPC, whereas SRAS shifts move the entire SRPC curve: {ans}."
        qs.append(vq(slug, sk, 5, "phillips-curve-graphs", elo, prompt, ans, dists, expl, img))

    return qs


# ---------------------------------------------------------------------------
# 8. AP Statistics (10)
# ---------------------------------------------------------------------------
def build_stats() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-statistics"

    # 5 Normal distribution shaded-area plots (Empirical Rule)
    norm_cases = [
        (-1, 1, "68%", ["95%", "34%", "16%"], 1400, "Within 1 standard deviation of the mean lies 68% of a Normal distribution."),
        (-2, 2, "95%", ["68%", "99.7%", "47.5%"], 1400, "Within 2 standard deviations of the mean lies 95% of a Normal distribution."),
        (1, 4, "16%", ["32%", "2.5%", "34%"], 1450, "Above +1 SD lies half of (100% - 68%), which is 16%."),
        (2, 4, "2.5%", ["5%", "16%", "0.15%"], 1500, "Above +2 SD lies half of (100% - 95%), which is 2.5%."),
        (-2, 1, "81.5%", ["68%", "84%", "95%"], 1550, "From -2 SD to 0 is 47.5% and from 0 to +1 SD is 34%, totaling 81.5%."),
    ]
    for i, (z1, z2, ans, dists, elo, expl) in enumerate(norm_cases, 1):
        sk = f"stat-vis-norm-{i:02d}"
        fig, ax = _new_fig()
        zs = np.linspace(-3.5, 3.5, 300)
        pdf = (1 / np.sqrt(2 * np.pi)) * np.exp(-0.5 * zs ** 2)
        ax.plot(zs, pdf, color=INK, linewidth=2.0)
        mask = (zs >= z1) & (zs <= z2)
        ax.fill_between(zs[mask], pdf[mask], 0, color=BLUE, alpha=0.35)
        ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
        ax.set_yticks([])
        ax.set_xlabel("z-score (standard deviations from mean)", color=INK, fontweight="bold")
        ax.set_title("Standard Normal Distribution Shaded Region", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        prompt = f"Using the Empirical Rule (68-95-99.7), approximately what percentage of observations fall in the shaded region from $z = {z1}$ to $z = {z2}$ (or tail) shown above?"
        qs.append(vq(slug, sk, 1, "normal-graphs", elo, prompt, ans, dists, expl, img))

    # 5 Residual plots (curved, fan-shaped, random)
    rng = np.random.default_rng(42)
    res_cases = [
        ("curved", "A linear model is NOT appropriate because the residuals show a clear curved pattern",
         ["A linear model is appropriate", "The slope must be zero", "There is constant variance with linear fit"], 1500),
        ("fan", "The Equal Standard Deviation (constant variance) condition for slope inference is violated",
         ["A linear fit is perfect with constant spread", "The sample size is too large", "Residuals must sum to 1"], 1550),
        ("random", "A linear model is appropriate because residuals scatter randomly around 0 with constant spread",
         ["A nonlinear exponential model is required", "The correlation must be zero", "The data contain extreme leverage"], 1450),
        ("curved_down", "A nonlinear model is needed because the residual plot displays a systematic inverted-U curve",
         ["The linear model fits well", "Residual sum is nonzero", "The slope is undefined"], 1500),
        ("random2", "No obvious pattern or fanning appears in the residuals, supporting Linearity and Equal SD",
         ["Linearity is violated", "Equal variance is violated", "A quadratic model is strictly required"], 1500),
    ]
    for i, (kind, ans, dists, elo) in enumerate(res_cases, 1):
        sk = f"stat-vis-resid-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(1, 10, 40)
        if kind == "curved":
            rs = 0.6 * (xs - 5.5) ** 2 - 4.0 + rng.normal(0, 0.5, len(xs))
        elif kind == "curved_down":
            rs = -0.5 * (xs - 5.5) ** 2 + 3.5 + rng.normal(0, 0.5, len(xs))
        elif kind == "fan":
            rs = rng.normal(0, 0.35 * xs)
        else:
            rs = rng.normal(0, 1.4, len(xs))
        ax.scatter(xs, rs, color=BLUE, s=26, alpha=0.85)
        ax.axhline(0, color=RED, linestyle="--", linewidth=1.4)
        ax.set_xlabel("Explanatory Variable x", color=INK, fontweight="bold")
        ax.set_ylabel("Residual (y - y-hat)", color=INK, fontweight="bold")
        ax.set_title("Residual Plot for Least-Squares Regression", color=INK, fontsize=10, fontweight="bold")
        img = _save_fig(fig, slug, sk)

        prompt = f"Inspect Residual Plot {i} shown above from a least-squares linear regression. What is the BEST statistical conclusion?"
        expl = f"Residual plot diagnosis: {ans}."
        qs.append(vq(slug, sk, 2, "residual-plot-graphs", elo, prompt, ans, dists, expl, img))

    return qs


def _sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def write_visual_sql(out_path: Path, questions: list[dict]) -> None:
    lines = [
        "-- Seed 120 verified visual diagram/graph AP questions across 8 high-visual AP courses.",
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
    print(f"Wrote {out_path} ({len(questions)} visual rows)")


def main() -> None:
    questions = (
        build_phys1()
        + build_cmech()
        + build_cem()
        + build_calc_ab()
        + build_calc_bc()
        + build_micro()
        + build_macro()
        + build_stats()
    )
    assert len(questions) == 120, f"Expected 120, got {len(questions)}"
    assert len({item["seed_key"] for item in questions}) == 120, "Duplicate seed_key"
    assert len({item["prompt_md"] for item in questions}) == 120, "Duplicate prompt_md"
    for item in questions:
        assert item["elo_rating"] >= 1350, f"Not hard: {item['seed_key']}"
        rendered = [plain_math(c["text"]) for c in item["choices_json"]]
        assert len(set(rendered)) == 4, f"Duplicate rendered choices: {item['seed_key']}"
        p = ROOT / item["image_url"]
        assert p.is_file() and p.stat().st_size > 1000, f"Missing diagram PNG: {p}"
    print("VALIDATED 120 visual questions (100% hard, 120 PNGs verified on disk)")
    write_visual_sql(OUT_SQL, questions)


if __name__ == "__main__":
    main()
