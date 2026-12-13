"""Generate 200 additional hard, deterministic matplotlib diagram AP questions across 11 courses."""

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
OUT_SQL = ROOT / "supabase" / "migrations" / "20261213192500_seed_visual_questions_200.sql"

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


def _pick3(ans: str, cands: list[str]) -> list[str]:
    out = [c for c in dict.fromkeys(cands) if c != ans]
    assert len(out) >= 3, f"Need 3 distinct distractors for {ans}, got {out}"
    return out[:3]


# ---------------------------------------------------------------------------
# 1. AP Chemistry (30): Titration Curves (10), Energy Diagrams (10), PES (10)
# ---------------------------------------------------------------------------
def build_chem() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-chemistry"

    # 10 Weak-acid titration curves -> read pKa at half-equivalence
    titr_cases = [
        (3.8, 20, 1500), (4.2, 24, 1500), (4.8, 30, 1500), (5.0, 16, 1550), (3.4, 28, 1550),
        (5.4, 20, 1550), (6.2, 26, 1600), (4.5, 40, 1600), (3.2, 18, 1600), (5.8, 32, 1650),
    ]
    for i, (pka, veq, elo) in enumerate(titr_cases, 1):
        sk = f"chem-vis2-titr-{i:02d}"
        fig, ax = _new_fig()
        v1 = np.linspace(0.5, veq - 0.8, 80)
        ph1 = pka + np.log10(v1 / (veq - v1))
        v2 = np.linspace(veq + 0.8, veq * 1.5, 50)
        ph2 = 12.2 + 0.4 * np.log10((v2 - veq) / veq + 0.1)
        vs = np.concatenate([v1, [veq], v2])
        phs = np.concatenate([ph1, [8.8], ph2])
        ax.plot(vs, phs, color=BLUE, linewidth=2.3)
        ax.scatter([veq / 2, veq], [pka, 8.8], color=RED, zorder=5, s=36)
        ax.axvline(veq, color=MUTED, linestyle=":", linewidth=1.3)
        ax.annotate(f"Half-eq ({veq/2:g} mL, pH {pka})", (veq / 2, pka), textcoords="offset points", xytext=(6, -14), fontsize=8, fontweight="bold", color=RED)
        ax.annotate(f"Eq ({veq} mL)", (veq, 8.8), textcoords="offset points", xytext=(-44, 6), fontsize=8, fontweight="bold", color=INK)
        ax.set_xlim(0, veq * 1.55)
        ax.set_ylim(0, 14)
        ax.set_xlabel("Volume of NaOH Added (mL)", fontweight="bold")
        ax.set_ylabel("pH", fontweight="bold")
        ax.set_title("Weak Acid Titrated with Strong Base", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        ans = f"{pka:g}"
        dists = _pick3(ans, ["8.8", "7.0", f"{round(14 - pka, 1):g}", f"{round(pka + 1.5, 1):g}"])
        prompt = f"Titration Curve {i} above shows a weak monoprotic acid titrated with NaOH, reaching equivalence at {veq} mL. Based on the half-equivalence point, what is the $\\text{{p}}K_a$ of the weak acid?"
        expl = f"At the half-equivalence point ({veq / 2:g} mL), $[\\text{{HA}}] = [A^-]$, so $\\text{{p}}K_a = \\text{{pH}} = {pka:g}$."
        qs.append(vq(slug, sk, 8, "titration-curves", elo, prompt, ans, dists, expl, img))

    # 10 Reaction coordinate diagrams -> read Delta H and Ea
    rxn_cases = [
        (40, 110, 15, 1450), (30, 95, 70, 1500), (60, 140, 20, 1500), (50, 120, 85, 1550),
        (80, 150, 30, 1550), (25, 105, 65, 1550), (70, 130, 10, 1600), (45, 125, 80, 1600),
        (90, 160, 40, 1600), (35, 115, 75, 1650),
    ]
    for i, (e_r, e_ts, e_p, elo) in enumerate(rxn_cases, 1):
        sk = f"chem-vis2-rxn-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(0, 10, 200)
        # Smooth reaction profile with plateau -> peak -> plateau
        ys = e_r + (e_p - e_r) / (1 + np.exp(-1.4 * (xs - 5.0))) + (e_ts - 0.5 * (e_r + e_p)) * np.exp(-0.5 * ((xs - 5.0) / 1.2) ** 2)
        ax.plot(xs, ys, color=BLUE, linewidth=2.4)
        ax.axhline(e_r, color=MUTED, linestyle=":", linewidth=1.1)
        ax.axhline(e_p, color=MUTED, linestyle=":", linewidth=1.1)
        ax.annotate(f"Reactants ({e_r} kJ)", (0.3, e_r + 4), fontsize=8.5, fontweight="bold", color=INK)
        ax.annotate(f"Peak ({e_ts} kJ)", (4.2, e_ts + 4), fontsize=8.5, fontweight="bold", color=RED)
        ax.annotate(f"Products ({e_p} kJ)", (7.2, e_p + 4), fontsize=8.5, fontweight="bold", color=INK)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, e_ts + 25)
        ax.set_xticks([])
        ax.set_xlabel("Reaction Progress", fontweight="bold")
        ax.set_ylabel("Potential Energy (kJ/mol)", fontweight="bold")
        ax.set_title("Reaction Energy Profile", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        dh = e_p - e_r
        ea = e_ts - e_r
        ans = f"Ea = {ea} kJ/mol, Delta H = {dh:+d} kJ/mol"
        dists = _pick3(ans, [
            f"Ea = {e_ts - e_p} kJ/mol, Delta H = {dh:+d} kJ/mol",
            f"Ea = {ea} kJ/mol, Delta H = {-dh:+d} kJ/mol",
            f"Ea = {e_ts} kJ/mol, Delta H = {dh:+d} kJ/mol",
        ])
        prompt = f"The potential energy diagram above shows reactants at {e_r} kJ/mol, the transition state peak at {e_ts} kJ/mol, and products at {e_p} kJ/mol. What are the forward activation energy $E_a$ and enthalpy change $\\Delta H$?"
        expl = f"Forward $E_a = E_{{\\text{{peak}}}} - E_{{\\text{{reactants}}}} = {e_ts} - {e_r} = {ea}$ kJ/mol, and $\\Delta H = E_{{\\text{{products}}}} - E_{{\\text{{reactants}}}} = {e_p} - {e_r} = {dh:+d}$ kJ/mol."
        qs.append(vq(slug, sk, 5, "reaction-energy-profiles", elo, prompt, ans, dists, expl, img))

    # 10 PES spectra -> identify exact element from subshell peak heights
    pes_cases = [
        ("Carbon (C)", [2, 2, 2], ["1s", "2s", "2p"], ["Oxygen (O)", "Nitrogen (N)", "Boron (B)"], 1500),
        ("Nitrogen (N)", [2, 2, 3], ["1s", "2s", "2p"], ["Carbon (C)", "Oxygen (O)", "Fluorine (F)"], 1500),
        ("Oxygen (O)", [2, 2, 4], ["1s", "2s", "2p"], ["Nitrogen (N)", "Fluorine (F)", "Neon (Ne)"], 1500),
        ("Fluorine (F)", [2, 2, 5], ["1s", "2s", "2p"], ["Oxygen (O)", "Neon (Ne)", "Chlorine (Cl)"], 1550),
        ("Neon (Ne)", [2, 2, 6], ["1s", "2s", "2p"], ["Fluorine (F)", "Sodium (Na)", "Oxygen (O)"], 1500),
        ("Sodium (Na)", [2, 2, 6, 1], ["1s", "2s", "2p", "3s"], ["Magnesium (Mg)", "Neon (Ne)", "Lithium (Li)"], 1550),
        ("Magnesium (Mg)", [2, 2, 6, 2], ["1s", "2s", "2p", "3s"], ["Sodium (Na)", "Aluminum (Al)", "Beryllium (Be)"], 1550),
        ("Aluminum (Al)", [2, 2, 6, 2, 1], ["1s", "2s", "2p", "3s", "3p"], ["Magnesium (Mg)", "Silicon (Si)", "Boron (B)"], 1600),
        ("Silicon (Si)", [2, 2, 6, 2, 2], ["1s", "2s", "2p", "3s", "3p"], ["Aluminum (Al)", "Phosphorus (P)", "Carbon (C)"], 1600),
        ("Phosphorus (P)", [2, 2, 6, 2, 3], ["1s", "2s", "2p", "3s", "3p"], ["Silicon (Si)", "Sulfur (S)", "Nitrogen (N)"], 1650),
    ]
    for i, (elem, heights, labels, bad, elo) in enumerate(pes_cases, 1):
        sk = f"chem-vis2-pes-{i:02d}"
        fig, ax = _new_fig()
        xs = np.arange(len(heights))
        ax.bar(xs, heights, width=0.28, color=BLUE, edgecolor=INK)
        for x_pos, h in zip(xs, heights, strict=True):
            ax.text(x_pos, h + 0.2, str(h), ha="center", fontsize=9, fontweight="bold", color=INK)
        ax.set_xticks(xs)
        ax.set_xticklabels([f"Peak {k + 1}" for k in range(len(heights))])
        ax.set_ylim(0, max(heights) + 1.5)
        ax.set_xlabel("Binding Energy (Decreasing Left -> Right)", fontweight="bold")
        ax.set_ylabel("Relative Number of Electrons", fontweight="bold")
        ax.set_title("Simulated Photoelectron Spectrum (PES)", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        tot_e = sum(heights)
        cfg = " ".join(f"{lb}^{h}" for lb, h in zip(labels, heights, strict=True))
        prompt = f"The complete photoelectron spectrum above shows {len(heights)} subshell peaks ordered from highest to lowest binding energy, with relative electron heights {heights}. Which neutral element produced this spectrum?"
        expl = f"Summing relative peak heights gives {tot_e} total electrons (${cfg}$), which is {elem}."
        qs.append(vq(slug, sk, 1, "pes-spectra", elo, prompt, elem, bad, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 2. AP Biology (25): Enzyme Kinetics (9), Logistic N(t) (8), Osmosis Lab (8)
# ---------------------------------------------------------------------------
def build_bio() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-biology"

    # 9 Enzyme kinetics V vs [S] curves (competitive vs noncompetitive inhibition)
    enz_cases = [
        ("comp", 100, 10, 30, "Competitive inhibition (Vmax unchanged, apparent Km increases)", 1500),
        ("noncomp", 100, 10, 50, "Noncompetitive inhibition (Vmax decreases, Km unchanged)", 1500),
        ("comp", 80, 8, 24, "Competitive inhibition (high substrate overcomes the inhibitor)", 1550),
        ("noncomp", 120, 12, 60, "Noncompetitive inhibition (excess substrate cannot restore Vmax)", 1550),
        ("comp", 90, 6, 20, "Competitive inhibitor binding reversibly to the active site", 1550),
        ("noncomp", 110, 15, 55, "Allosteric noncompetitive inhibitor reducing functional enzyme count", 1600),
        ("comp", 70, 5, 18, "Competitive inhibition because both curves approach the same Vmax plateau", 1600),
        ("noncomp", 140, 10, 70, "Noncompetitive inhibition because the plateau rate drops by half", 1600),
        ("comp", 100, 12, 36, "Competitive inhibition shifting the curve right without lowering Vmax", 1650),
    ]
    for i, (kind, vmax, km, mod_val, ans, elo) in enumerate(enz_cases, 1):
        sk = f"bio-vis2-enz-{i:02d}"
        fig, ax = _new_fig()
        s = np.linspace(0, 160, 250)
        v_ctrl = vmax * s / (km + s)
        if kind == "comp":
            v_inh = vmax * s / (mod_val + s)
        else:
            v_inh = mod_val * s / (km + s)
        ax.plot(s, v_ctrl, color=BLUE, linewidth=2.3, label="No Inhibitor (Control)")
        ax.plot(s, v_inh, color=RED, linestyle="--", linewidth=2.3, label="With Inhibitor")
        ax.set_xlabel("Substrate Concentration [S] (mM)", fontweight="bold")
        ax.set_ylabel("Reaction Velocity V", fontweight="bold")
        ax.set_title(f"Enzyme Kinetics Curve (Trial {i})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        if kind == "comp":
            dists = [
                "Noncompetitive inhibition (Vmax drops permanently)",
                "Enzyme denaturation from boiling (rate drops to zero)",
                "Allosteric activation (rate exceeds control at all [S])",
            ]
        else:
            dists = [
                "Competitive inhibition (high [S] restores full Vmax)",
                "Allosteric activation (Vmax increases above control)",
                "Substrate saturation with no inhibitor present",
            ]
        prompt = f"In Enzyme Kinetics Trial {i} above, compare the inhibited curve (red dashed) to the uninhibited control (blue solid). Which mechanism BEST explains the graph?"
        expl = f"Comparing the plateau ($V_{{\\max}}$) and half-max concentration ($K_m$) identifies: {ans}."
        qs.append(vq(slug, sk, 3, "enzyme-kinetics-graphs", elo, prompt, ans, dists, expl, img))

    # 8 Logistic growth N(t) S-curves -> read K and K/2 max growth
    log_cases = [
        (400, 1450), (600, 1500), (800, 1500), (1000, 1500),
        (500, 1550), (1200, 1550), (700, 1600), (1600, 1600),
    ]
    for i, (k_cap, elo) in enumerate(log_cases, 1):
        sk = f"bio-vis2-log-{i:02d}"
        fig, ax = _new_fig()
        ts = np.linspace(0, 12, 200)
        ns = k_cap / (1 + 25 * np.exp(-0.8 * ts))
        ax.plot(ts, ns, color=BLUE, linewidth=2.4)
        ax.axhline(k_cap, color=RED, linestyle="--", linewidth=1.4, label=f"Asymptote K = {k_cap}")
        ax.set_ylim(0, k_cap * 1.18)
        ax.set_xlabel("Time (generations)", fontweight="bold")
        ax.set_ylabel("Population Size N", fontweight="bold")
        ax.set_title("Logistic Population Growth Curve", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ans = f"K = {k_cap}, fastest growth at N = {k_cap // 2}"
        dists = [
            f"K = {k_cap}, fastest growth at N = {k_cap}",
            f"K = {k_cap // 2}, fastest growth at N = {k_cap}",
            f"K = {k_cap}, fastest growth at N = 0",
        ]
        prompt = f"The population growth curve above levels off at carrying capacity $K = {k_cap}$. What are $K$ and the population size $N$ at which $dN/dt$ is maximized?"
        expl = f"The horizontal asymptote gives $K = {k_cap}$, and logistic growth rate $dN/dt$ peaks at the inflection point $N = K/2 = {k_cap // 2}$."
        qs.append(vq(slug, sk, 8, "logistic-growth-graphs", elo, prompt, ans, dists, expl, img))

    # 8 AP Bio Potato Osmosis Lab plots (% mass change vs sucrose molarity -> x-intercept = isotonic)
    osm_cases = [
        (0.25, 1450), (0.30, 1500), (0.35, 1500), (0.40, 1550),
        (0.45, 1550), (0.50, 1600), (0.55, 1600), (0.60, 1650),
    ]
    for i, (iso, elo) in enumerate(osm_cases, 1):
        sk = f"bio-vis2-osm-{i:02d}"
        fig, ax = _new_fig()
        ms = np.array([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        pct = -40.0 * (ms - iso)
        ax.plot(ms, pct, color=BLUE, linewidth=2.2, marker="o", markersize=5)
        ax.axhline(0, color=INK, linewidth=1.1)
        ax.scatter([iso], [0], color=RED, zorder=6, s=42)
        ax.annotate(f"0% at {iso:.2f} M", (iso, 0), textcoords="offset points", xytext=(6, 8), fontsize=8.5, fontweight="bold", color=RED)
        ax.set_xlabel("External Sucrose Molarity (M)", fontweight="bold")
        ax.set_ylabel("Percent Change in Mass (%)", fontweight="bold")
        ax.set_title("Potato Core Osmosis Assay", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        ans = f"{iso:.2f} M"
        dists = _pick3(ans, ["0.00 M", f"{iso + 0.20:.2f} M", f"{max(0.05, iso - 0.15):.2f} M", "1.00 M"])
        prompt = f"Potato cores were soaked in sucrose solutions of varying molarity, producing the line above crossing $0\\%$ mass change at ${iso:.2f}$ M. What is the estimated isotonic sucrose concentration of the potato cells?"
        expl = f"Zero net mass change means zero net osmosis, so the cell's internal solute concentration equals the x-intercept: ${iso:.2f}$ M."
        qs.append(vq(slug, sk, 2, "osmosis-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 3. AP Precalculus (25): Sinusoids (9), Rational Asymptotes (8), Semi-log (8)
# ---------------------------------------------------------------------------
def build_precalc() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-precalculus"

    # 9 Sinusoids y = A cos(2*pi*x/P) + D
    sin_cases = [
        (3, 4, 2, 1450), (4, 6, -1, 1500), (2, 8, 5, 1500), (5, 4, 1, 1550), (3, 10, -2, 1550),
        (6, 6, 3, 1600), (2, 12, -3, 1550), (4, 8, 4, 1600), (5, 10, -1, 1650),
    ]
    for i, (amp, per, mid, elo) in enumerate(sin_cases, 1):
        sk = f"pre-vis2-sin-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(0, 2 * per, 300)
        ys = amp * np.cos(2 * np.pi * xs / per) + mid
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.axhline(mid, color=RED, linestyle="--", linewidth=1.3, label=f"Midline y = {mid}")
        ax.set_xlim(0, 2 * per)
        ax.set_ylim(mid - amp - 1.5, mid + amp + 2.0)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("f(x)", fontweight="bold")
        ax.set_title("Sinusoidal Function Graph", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ans = f"Amplitude {amp}, Period {per}, Midline y = {mid}"
        dists = [
            f"Amplitude {2 * amp}, Period {per}, Midline y = {mid}",
            f"Amplitude {amp}, Period {2 * per}, Midline y = {mid}",
            f"Amplitude {amp}, Period {per // 2}, Midline y = {mid}",
        ]
        prompt = f"The sinusoidal graph above oscillates between $y = {mid - amp}$ and $y = {mid + amp}$, completing two full cycles over $[0, {2 * per}]$. What are its amplitude, period, and midline?"
        expl = f"Amplitude $= ({mid + amp} - ({mid - amp}))/2 = {amp}$, midline $y = {mid}$, and one full cycle spans period $P = {per}$."
        qs.append(vq(slug, sk, 3, "sinusoidal-graphs", elo, prompt, ans, dists, expl, img))

    # 8 Rational function graphs with vertical & horizontal asymptotes
    rat_cases = [
        (2, 3, 1500), (-1, 4, 1500), (3, -2, 1550), (-2, 1, 1550),
        (4, 2, 1600), (-3, -1, 1600), (1, 5, 1550), (5, -3, 1650),
    ]
    for i, (va, ha, elo) in enumerate(rat_cases, 1):
        sk = f"pre-vis2-rat-{i:02d}"
        fig, ax = _new_fig()
        x1 = np.linspace(va - 6, va - 0.25, 150)
        x2 = np.linspace(va + 0.25, va + 6, 150)
        ax.plot(x1, ha + 1.0 / (x1 - va), color=BLUE, linewidth=2.2)
        ax.plot(x2, ha + 1.0 / (x2 - va), color=BLUE, linewidth=2.2)
        ax.axvline(va, color=RED, linestyle="--", linewidth=1.4, label=f"VA: x = {va}")
        ax.axhline(ha, color=GREEN, linestyle="--", linewidth=1.4, label=f"HA: y = {ha}")
        ax.set_xlim(va - 6, va + 6)
        ax.set_ylim(ha - 6, ha + 6)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("r(x)", fontweight="bold")
        ax.set_title("Rational Function with Asymptotes", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        va_expr = f"x - {va}" if va > 0 else f"x + {abs(va)}"
        va_bad = f"x + {va}" if va > 0 else f"x - {abs(va)}"
        ans = f"r(x) = {ha} + 1/({va_expr})"
        dists = [
            f"r(x) = {ha} + 1/({va_bad})",
            f"r(x) = {va} + 1/(x - {ha})",
            f"r(x) = {-ha} + 1/({va_expr})",
        ]
        prompt = f"The rational function graphed above has a vertical asymptote at $x = {va}$ and a horizontal asymptote at $y = {ha}$. Which equation matches the graph?"
        expl = f"A vertical asymptote at $x = {va}$ requires denominator $({va_expr})$, and horizontal asymptote $y = {ha}$ adds the constant shift {ha}."
        qs.append(vq(slug, sk, 1, "rational-graphs", elo, prompt, ans, dists, expl, img))

    # 8 Semi-log plots (log10(y) vs x linear -> y = a * 10^(mx))
    slog_cases = [
        (1, 1, 1500), (2, 1, 1500), (1, 2, 1550), (0, 2, 1550),
        (2, 0.5, 1600), (3, -1, 1600), (4, -1, 1600), (1, 3, 1650),
    ]
    for i, (b_int, slope, elo) in enumerate(slog_cases, 1):
        sk = f"pre-vis2-slog-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(0, 4, 100)
        ys = b_int + slope * xs
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.scatter([0, 2], [b_int, b_int + 2 * slope], color=RED, zorder=5, s=36)
        ax.annotate(f"(0, {b_int})", (0, b_int), textcoords="offset points", xytext=(6, 6), fontsize=8.5, fontweight="bold")
        ax.annotate(f"(2, {b_int + 2 * slope:g})", (2, b_int + 2 * slope), textcoords="offset points", xytext=(6, 6), fontsize=8.5, fontweight="bold")
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("log10(y)", fontweight="bold")
        ax.set_title("Semi-Log Plot: log10(y) vs. x", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        a_val = 10 ** b_int
        base_str = f"10^({slope:g})" if slope != int(slope) else f"{10 ** int(slope):g}" if slope >= 0 else "0.1"
        ans = f"Exponential: y = {a_val} * ({base_str})^x" if slope != int(slope) else f"Exponential: initial value {a_val}, factor {base_str} per unit x"
        dists = [
            f"Linear: y = {b_int} + {slope:g}x",
            f"Quadratic: y = {a_val}x squared",
            f"Logarithmic: y = {b_int} + {slope:g} times common log of x",
        ]
        prompt = f"The semi-log plot above graphs $\\log_{{10}}(y)$ versus $x$ as a straight line through $(0, {b_int})$ and $(2, {b_int + 2 * slope:g})$. What model describes $y$ as a function of $x$?"
        expl = f"A linear semi-log plot $\\log_{{10}}(y) = {b_int} + {slope:g}x$ means $y$ is exponential: $y = 10^{{{b_int}}} \\cdot (10^{{{slope:g}}})^x$."
        qs.append(vq(slug, sk, 2, "semi-log-plots", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 4. AP Physics 1 (20): a(t) delta-v (10), omega(t) delta-theta (10)
# ---------------------------------------------------------------------------
def build_phys1_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-1"

    # 10 a(t) rectangle + triangle graphs -> final velocity vf = v0 + area
    at_cases = [
        (4, 3, 4, 6, 1450), (2, 5, 2, 6, 1450), (0, 6, 3, 5, 1500), (10, -2, 4, 6, 1500),
        (5, 4, 3, 7, 1550), (8, -4, 2, 4, 1550), (3, 2, 5, 9, 1550), (12, -3, 2, 6, 1600),
        (6, 5, 4, 6, 1600), (0, 8, 2, 5, 1650),
    ]
    for i, (v0, a_val, t1, t2, elo) in enumerate(at_cases, 1):
        sk = f"p1-vis2-at-{i:02d}"
        fig, ax = _new_fig()
        xs = [0, t1, t2]
        ys = [a_val, a_val, 0]
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.fill_between(xs, ys, 0, color=BLUE, alpha=0.14)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.set_xlim(0, t2 + 1)
        ax.set_ylim(min(0, a_val) - 2, max(0, a_val) + 2)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Acceleration a (m/s^2)", fontweight="bold")
        ax.set_title("Acceleration vs. Time Graph", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        dv = a_val * t1 + 0.5 * a_val * (t2 - t1)
        vf = v0 + dv
        ans = f"{vf:g} m/s"
        dists = _pick3(ans, [f"{dv:g} m/s", f"{v0 + a_val * t2:g} m/s", f"{v0 + a_val * t1:g} m/s", f"{vf + 4:g} m/s"])
        prompt = f"An object starts with $v_0 = {v0}$ m/s and has the $a(t)$ graph shown above (constant $a = {a_val}\\text{{ m/s}}^2$ for $0 \\le t \\le {t1}$ s, then dropping linearly to $0$ at $t = {t2}$ s). What is its velocity at $t = {t2}$ s?"
        expl = f"Velocity change equals area under $a(t)$: $\\Delta v = ({a_val})({t1}) + \\frac{{1}}{{2}}({a_val})({t2 - t1}) = {dv:g}$ m/s, so $v_f = {v0} + ({dv:g}) = {vf:g}$ m/s."
        qs.append(vq(slug, sk, 1, "acceleration-graphs", elo, prompt, ans, dists, expl, img))

    # 10 omega(t) angular velocity graphs -> angular displacement Delta theta
    wt_cases = [
        (2, 10, 4, 1450), (0, 12, 5, 1500), (4, 16, 6, 1500), (6, 14, 5, 1550), (0, 20, 4, 1550),
        (5, 15, 6, 1550), (8, 12, 8, 1600), (10, 2, 4, 1600), (12, 0, 6, 1600), (3, 9, 8, 1650),
    ]
    for i, (w0, w1, t_end, elo) in enumerate(wt_cases, 1):
        sk = f"p1-vis2-wt-{i:02d}"
        fig, ax = _new_fig()
        ax.plot([0, t_end], [w0, w1], color=RED, linewidth=2.4)
        ax.fill_between([0, t_end], [w0, w1], 0, color=RED, alpha=0.13)
        ax.scatter([0, t_end], [w0, w1], color=INK, zorder=5, s=28)
        ax.set_xlim(0, t_end + 1)
        ax.set_ylim(0, max(w0, w1) + 4)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Angular Velocity (rad/s)", fontweight="bold")
        ax.set_title("Angular Velocity vs. Time Graph", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        dth = 0.5 * (w0 + w1) * t_end
        ans = f"{dth:g} rad"
        dists = _pick3(ans, [f"{max(w0, w1) * t_end:g} rad", f"{abs(w1 - w0) / t_end:g} rad", f"{dth / 2:g} rad", f"{dth + 10:g} rad"])
        prompt = f"A spinning flywheel's angular velocity changes linearly from $\\omega_0 = {w0}$ rad/s to $\\omega = {w1}$ rad/s over {t_end} s as graphed above. What is its total angular displacement $\\Delta\\theta$?"
        expl = f"Angular displacement equals area under $\\omega(t)$: $\\Delta\\theta = \\frac{{1}}{{2}}({w0} + {w1})({t_end}) = {dth:g}$ rad."
        qs.append(vq(slug, sk, 7, "rotational-kinematics-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 5. AP Physics C: Mechanics (20): Signed F(x) work -> vf (10), tau(t) -> wf (10)
# ---------------------------------------------------------------------------
def build_cmech_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-mech"

    # 10 Signed F(x) graphs -> net work & final speed from rest
    fx_cases = [
        (16, 4, -8, 6, 2, 1500), (20, 5, -10, 7, 2, 1500), (24, 4, -6, 8, 3, 1550), (30, 6, -15, 8, 3, 1550),
        (18, 4, -6, 6, 2, 1550), (40, 4, -20, 6, 4, 1600), (25, 6, -10, 9, 3, 1600), (36, 4, -12, 6, 4, 1600),
        (28, 4, -8, 6, 2, 1650), (32, 5, -16, 7, 4, 1650),
    ]
    for i, (f1, x1, f2, x2, m, elo) in enumerate(fx_cases, 1):
        sk = f"cm-vis2-sfx-{i:02d}"
        fig, ax = _new_fig()
        xs = [0, x1, x2]
        ys = [f1, 0, f2]
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.fill_between([0, x1], [f1, 0], 0, color=GREEN, alpha=0.16)
        ax.fill_between([x1, x2], [0, f2], 0, color=RED, alpha=0.16)
        ax.set_xlabel("Position x (m)", fontweight="bold")
        ax.set_ylabel("Force F (N)", fontweight="bold")
        ax.set_title("Variable Force F(x) with Signed Work", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        w_net = 0.5 * x1 * f1 + 0.5 * (x2 - x1) * f2
        ans = f"{w_net:g} J"
        dists = _pick3(ans, [f"{0.5 * x1 * f1 - 0.5 * (x2 - x1) * f2:g} J", f"{0.5 * x1 * f1:g} J", f"{w_net / m:g} J", f"{w_net * 2:g} J"])
        prompt = f"A {m} kg particle moves along the $x$-axis under the force $F(x)$ graphed above ($F(0) = {f1}$ N, $F({x1}) = 0$, $F({x2}) = {f2}$ N). What is the net work done from $x = 0$ to $x = {x2}$ m?"
        expl = f"Net work equals signed area under $F(x)$: $\\frac{{1}}{{2}}({x1})({f1}) + \\frac{{1}}{{2}}({x2 - x1})({f2}) = {w_net:g}$ J."
        qs.append(vq(slug, sk, 3, "variable-force-work", elo, prompt, ans, dists, expl, img))

    # 10 Torque-time tau(t) graphs -> angular velocity wf = Delta L / I
    tt_cases = [
        (12, 4, 3, 1500), (20, 5, 5, 1500), (18, 6, 6, 1550), (24, 4, 4, 1550), (30, 6, 5, 1550),
        (16, 5, 2, 1600), (28, 4, 7, 1600), (36, 4, 6, 1600), (15, 8, 5, 1650), (40, 5, 4, 1650),
    ]
    for i, (tpeak, dt, inert, elo) in enumerate(tt_cases, 1):
        sk = f"cm-vis2-tt-{i:02d}"
        fig, ax = _new_fig()
        ts = [0, dt / 2, dt]
        taus = [0, tpeak, 0]
        ax.plot(ts, taus, color=AMBER, linewidth=2.4)
        ax.fill_between(ts, taus, 0, color=AMBER, alpha=0.16)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Net Torque (N*m)", fontweight="bold")
        ax.set_title("Torque vs. Time Angular Impulse", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        dl = 0.5 * tpeak * dt
        wf = round(dl / inert, 2)
        ans = f"{wf:g} rad/s"
        dists = _pick3(ans, [f"{dl:g} rad/s", f"{round(wf * 2, 2):g} rad/s", f"{round(wf / 2, 2):g} rad/s", f"{round(tpeak / inert, 2):g} rad/s"])
        prompt = f"The triangular torque pulse shown above (peak {tpeak} N*m over {dt} s) acts on a stationary wheel with rotational inertia $I = {inert}\\text{{ kg}}\\cdot\\text{{m}}^2$. What is the wheel's final angular speed?"
        expl = f"Angular impulse $\\Delta L = \\frac{{1}}{{2}}({tpeak})({dt}) = {dl:g}$ N*m*s, so $\\omega_f = \\Delta L / I = {dl:g}/{inert} = {wf:g}$ rad/s."
        qs.append(vq(slug, sk, 5, "angular-impulse-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 6. AP Physics C: E&M (20): E(r) Gauss Spheres (10), RL I(t) Curves (10)
# ---------------------------------------------------------------------------
def build_cem_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-physics-c-em"

    # 10 E(r) radial field graphs (solid insulating sphere vs conducting shell)
    er_cases = [
        ("insul", 2.0, 40, 1500), ("cond", 2.0, 40, 1500), ("insul", 3.0, 36, 1550), ("cond", 3.0, 36, 1550),
        ("insul", 4.0, 64, 1550), ("cond", 4.0, 64, 1600), ("insul", 2.0, 80, 1600), ("cond", 2.0, 80, 1600),
        ("insul", 5.0, 100, 1650), ("cond", 5.0, 100, 1650),
    ]
    for i, (kind, rad, emax, elo) in enumerate(er_cases, 1):
        sk = f"em-vis2-er-{i:02d}"
        fig, ax = _new_fig()
        r_in = np.linspace(0, rad, 80)
        r_out = np.linspace(rad, 3 * rad, 150)
        e_in = emax * (r_in / rad) if kind == "insul" else np.zeros_like(r_in)
        e_out = emax * ((rad / r_out) ** 2)
        ax.plot(r_in, e_in, color=BLUE, linewidth=2.4)
        ax.plot(r_out, e_out, color=BLUE, linewidth=2.4)
        if kind == "cond":
            ax.plot([rad, rad], [0, emax], color=BLUE, linestyle=":", linewidth=1.6)
        ax.axvline(rad, color=RED, linestyle="--", linewidth=1.3, label=f"Radius R = {rad:g} m")
        ax.set_xlim(0, 3 * rad)
        ax.set_ylim(-4, emax * 1.18)
        ax.set_xlabel("Radial Distance r (m)", fontweight="bold")
        ax.set_ylabel("Electric Field E (N/C)", fontweight="bold")
        ax.set_title("Radial Electric Field E(r) vs. Distance", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        if kind == "insul":
            ans = f"Uniformly charged solid insulating sphere; E at r = {2 * rad:g} m is {emax / 4:g} N/C"
            dists = [
                f"Hollow conducting spherical shell; E at r = {2 * rad:g} m is {emax / 4:g} N/C",
                f"Uniformly charged solid insulating sphere; E at r = {2 * rad:g} m is {emax / 2:g} N/C",
                f"Point charge at origin; E at r = {2 * rad:g} m is {emax / 4:g} N/C",
            ]
            expl = f"Linear $E \\propto r$ for $r < R$ identifies a uniform insulating sphere, and inverse-square decay outside gives $E(2R) = {emax}/4 = {emax / 4:g}$ N/C."
        else:
            ans = f"Charged conducting sphere; E at r = {2 * rad:g} m is {emax / 4:g} N/C"
            dists = [
                f"Uniformly charged solid insulating sphere; E at r = {2 * rad:g} m is {emax / 4:g} N/C",
                f"Charged conducting sphere; E at r = {2 * rad:g} m is {emax / 2:g} N/C",
                f"Infinite line of charge; E at r = {2 * rad:g} m is {emax / 4:g} N/C",
            ]
            expl = f"$E = 0$ for all $r < R$ identifies a conductor in electrostatic equilibrium, and outside $E(2R) = E(R)/4 = {emax / 4:g}$ N/C."
        qs.append(vq(slug, sk, 1, "gauss-law-graphs", elo,
                     f"Graph {i} above shows electric field magnitude $E(r)$ around a charged sphere of radius $R = {rad:g}$ m with surface field $E(R) = {emax}$ N/C. Which object and field value at $r = {2 * rad:g}$ m match the graph?",
                     ans, dists, expl, img))

    # 10 RL current growth I(t) = Imax(1 - e^(-t/tau)) -> find inductance L = tau * R
    rl_cases = [
        (4.0, 2.0, 5, 1500), (6.0, 3.0, 10, 1500), (5.0, 4.0, 5, 1550), (8.0, 2.5, 4, 1550), (10.0, 5.0, 6, 1550),
        (3.0, 1.5, 8, 1600), (12.0, 4.0, 10, 1600), (6.0, 2.0, 15, 1600), (9.0, 3.0, 12, 1650), (5.0, 6.0, 5, 1650),
    ]
    for i, (imax, tau, res, elo) in enumerate(rl_cases, 1):
        sk = f"em-vis2-rl-{i:02d}"
        fig, ax = _new_fig()
        ts = np.linspace(0, 5 * tau, 250)
        cur = imax * (1.0 - np.exp(-ts / tau))
        i_tau = imax * (1.0 - math.exp(-1))
        ax.plot(ts, cur, color=GREEN, linewidth=2.3)
        ax.axhline(imax, color=MUTED, linestyle=":", linewidth=1.3, label=f"Steady I = {imax:g} A")
        ax.scatter([tau], [i_tau], color=RED, zorder=5, s=36)
        ax.annotate(f"({tau:g} s, {i_tau:.2f} A)", (tau, i_tau), textcoords="offset points", xytext=(8, -12), fontsize=8.5, color=RED, fontweight="bold")
        ax.set_xlim(0, 5 * tau)
        ax.set_ylim(0, imax * 1.18)
        ax.set_xlabel("Time t (s)", fontweight="bold")
        ax.set_ylabel("Current I (A)", fontweight="bold")
        ax.set_title("RL Circuit Current Growth Curve", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5, loc="lower right")
        img = _save_fig(fig, slug, sk)

        ind_l = tau * res
        ans = f"{ind_l:g} H"
        dists = _pick3(ans, [f"{tau / res:g} H", f"{res / tau:g} H", f"{ind_l * 2:g} H", f"{ind_l / 2:g} H"])
        prompt = f"An RL circuit with resistance $R = {res}\\,\\Omega$ produces the current-vs-time curve shown above, reaching $63.2\\%$ of steady-state current at $t = {tau:g}$ s. What is the inductance $L$?"
        expl = f"The RL time constant is $\\tau = L/R = {tau:g}$ s, so $L = \\tau R = ({tau:g})({res}) = {ind_l:g}$ H."
        qs.append(vq(slug, sk, 5, "rl-circuits", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 7. AP Calculus AB (15): Slope Fields (8), f''(x) Concavity Graphs (7)
# ---------------------------------------------------------------------------
def build_calc_ab_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-ab"

    # 8 Slope fields -> match dy/dx
    sf_cases = [
        ("dy/dx = x", lambda x, y: x, ["dy/dx = y", "dy/dx = -x", "dy/dx = x + y"], 1500, "Slopes depend only on x and are 0 along the y-axis (x = 0)."),
        ("dy/dx = y", lambda x, y: y, ["dy/dx = x", "dy/dx = -y", "dy/dx = x - y"], 1500, "Slopes depend only on y and are horizontal along the x-axis (y = 0)."),
        ("dy/dx = -x", lambda x, y: -x, ["dy/dx = x", "dy/dx = -y", "dy/dx = x*y"], 1500, "Slopes depend only on x, positive for x < 0 and negative for x > 0."),
        ("dy/dx = x + y", lambda x, y: x + y, ["dy/dx = x - y", "dy/dx = x*y", "dy/dx = y"], 1550, "Slopes are 0 along the diagonal line y = -x."),
        ("dy/dx = x - y", lambda x, y: x - y, ["dy/dx = x + y", "dy/dx = y - x", "dy/dx = x"], 1550, "Slopes are 0 along the diagonal line y = x and positive below it."),
        ("dy/dx = x*y", lambda x, y: 0.5 * x * y, ["dy/dx = x + y", "dy/dx = x/y", "dy/dx = y^2"], 1600, "Slopes are 0 on BOTH coordinate axes (x = 0 and y = 0), positive in QI and QIII."),
        ("dy/dx = -y", lambda x, y: -y, ["dy/dx = y", "dy/dx = -x", "dy/dx = x - y"], 1550, "Slopes depend only on y, pointing downward for y > 0 and upward for y < 0."),
        ("dy/dx = y - x", lambda x, y: y - x, ["dy/dx = x - y", "dy/dx = x + y", "dy/dx = y"], 1600, "Slopes are 0 along y = x and positive above the line y = x."),
    ]
    for i, (ans, fn, bad, elo, expl) in enumerate(sf_cases, 1):
        sk = f"ab-vis2-sf-{i:02d}"
        fig, ax = _new_fig(4.4, 3.8)
        xg, yg = np.meshgrid(np.linspace(-2.5, 2.5, 11), np.linspace(-2.5, 2.5, 11))
        dy = fn(xg, yg)
        dx = np.ones_like(dy)
        mag = np.hypot(dx, dy)
        ax.quiver(xg, yg, dx / mag, dy / mag, angles="xy", scale=16, headwidth=0, headlength=0, color=BLUE, pivot="mid", width=0.006)
        ax.axhline(0, color=INK, linewidth=0.9)
        ax.axvline(0, color=INK, linewidth=0.9)
        ax.set_xlim(-2.8, 2.8)
        ax.set_ylim(-2.8, 2.8)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("y", fontweight="bold")
        ax.set_title(f"Slope Field (Diagram {i})", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        prompt = f"Which differential equation is represented by Slope Field Diagram {i} shown above?"
        qs.append(vq(slug, sk, 7, "slope-fields", elo, prompt, ans, bad, expl, img))

    # 7 f''(x) graphs -> count inflection points (sign changes of f'')
    f2_cases = [
        ([-2, 1, 3], 3, 1500), ([-1, 2], 2, 1500), ([-3, 0, 2], 3, 1550), ([-2, 2], 2, 1550),
        ([-2, 0, 1, 3], 4, 1600), ([0, 3], 2, 1550), ([-3, -1, 2], 3, 1600),
    ]
    for i, (roots, count, elo) in enumerate(f2_cases, 1):
        sk = f"ab-vis2-f2-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(min(roots) - 0.8, max(roots) + 0.8, 300)
        ys = np.ones_like(xs)
        for r in roots:
            ys = ys * (xs - r)
        ys = ys / (np.max(np.abs(ys)) / 4.0)
        ax.plot(xs, ys, color=RED, linewidth=2.3)
        ax.axhline(0, color=INK, linewidth=1.0)
        ax.scatter(roots, [0] * len(roots), color=INK, zorder=5, s=34)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("f''(x)", fontweight="bold")
        ax.set_title(f"Graph of Second Derivative f''(x) (Plot {i})", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        ans = f"{count} inflection points"
        dists = _pick3(ans, [f"{count - 1} inflection points", f"{count + 1} inflection points", "1 inflection point", "0 inflection points"])
        prompt = f"The graph of the second derivative $f''(x)$ (Plot {i}) is shown above, crossing the $x$-axis cleanly at $x = {roots}$. How many points of inflection does the original function $f$ have on this interval?"
        expl = f"Each sign change of $f''(x)$ across the x-axis produces a point of inflection of $f$, giving {count} inflection points."
        qs.append(vq(slug, sk, 5, "concavity-inflection", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 8. AP Calculus BC (15): Parametric Curves (8), Taylor Poly Error Plots (7)
# ---------------------------------------------------------------------------
def build_calc_bc_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-calc-bc"

    # 8 Parametric ellipses x = a cos(t), y = b sin(t) -> identify equation & orientation
    par_cases = [
        (3, 2, 1, 1500), (4, 2, -1, 1500), (2, 5, 1, 1550), (5, 3, -1, 1550),
        (3, 4, 1, 1550), (6, 2, -1, 1600), (2, 4, 1, 1600), (5, 2, -1, 1650),
    ]
    for i, (a, b, sgn, elo) in enumerate(par_cases, 1):
        sk = f"bc-vis2-param-{i:02d}"
        fig, ax = _new_fig(4.6, 3.6)
        ts = np.linspace(0, 2 * np.pi, 300)
        xs = a * np.cos(ts)
        ys = sgn * b * np.sin(ts)
        ax.plot(xs, ys, color=BLUE, linewidth=2.3)
        ax.annotate("", xy=(a * math.cos(0.4), sgn * b * math.sin(0.4)),
                    xytext=(a * math.cos(0.1), sgn * b * math.sin(0.1)),
                    arrowprops={"arrowstyle": "->", "color": RED, "lw": 2.2})
        ax.axhline(0, color=INK, linewidth=0.8)
        ax.axvline(0, color=INK, linewidth=0.8)
        ax.set_xlim(-a - 1, a + 1)
        ax.set_ylim(-b - 1, b + 1)
        ax.set_aspect("equal")
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("y", fontweight="bold")
        ax.set_title("Parametric Curve (x(t), y(t))", fontsize=10, fontweight="bold", color=INK)
        img = _save_fig(fig, slug, sk)

        orient = "counterclockwise" if sgn > 0 else "clockwise"
        opp = "clockwise" if sgn > 0 else "counterclockwise"
        ans = f"x = {a} cos(t), y = {'-' if sgn < 0 else ''}{b} sin(t) ({orient})"
        dists = [
            f"x = {a} cos(t), y = {'' if sgn < 0 else '-'}{b} sin(t) ({opp})",
            f"x = {b} cos(t), y = {a} sin(t) ({orient})",
            f"x = {a} t, y = {b} t ({orient})",
        ]
        prompt = f"The parametric ellipse graphed above has semi-axes $a = {a}$ (horizontal) and $b = {b}$ (vertical), traced {orient} starting at $({a}, 0)$ for $t = 0$. Which parameterization matches?"
        expl = f"Horizontal amplitude {a} and vertical amplitude {b} with {orient} motion from $({a}, 0)$ gives {ans}."
        qs.append(vq(slug, sk, 9, "parametric-graphs", elo, prompt, ans, dists, expl, img))

    # 7 Taylor polynomial approximation plots vs sin(x) or cos(x)
    tay_cases = [
        ("sin", 1, "P1(x) = x", 1500), ("sin", 3, "P3(x) = x - x^3/6", 1550), ("sin", 5, "P5(x) = x - x^3/6 + x^5/120", 1600),
        ("cos", 2, "P2(x) = 1 - x^2/2", 1500), ("cos", 4, "P4(x) = 1 - x^2/2 + x^4/24", 1550),
        ("exp", 2, "P2(x) = 1 + x + x^2/2", 1550), ("exp", 3, "P3(x) = 1 + x + x^2/2 + x^3/6", 1600),
    ]
    for i, (fn, deg, label, elo) in enumerate(tay_cases, 1):
        sk = f"bc-vis2-tay-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(-3.0, 3.0, 250)
        if fn == "sin":
            true_y = np.sin(xs)
            poly_y = sum(((-1) ** k) * (xs ** (2 * k + 1)) / math.factorial(2 * k + 1) for k in range((deg + 1) // 2))
            fname = "sin(x)"
        elif fn == "cos":
            true_y = np.cos(xs)
            poly_y = sum(((-1) ** k) * (xs ** (2 * k)) / math.factorial(2 * k) for k in range(deg // 2 + 1))
            fname = "cos(x)"
        else:
            true_y = np.exp(xs)
            poly_y = sum((xs ** k) / math.factorial(k) for k in range(deg + 1))
            fname = "e^x"
        ax.plot(xs, true_y, color=BLUE, linewidth=2.3, label=f"f(x) = {fname}")
        ax.plot(xs, poly_y, color=RED, linestyle="--", linewidth=2.2, label=f"Degree-{deg} Taylor Poly")
        ax.set_ylim(-3.5, 6.5 if fn == "exp" else 3.5)
        ax.axhline(0, color=INK, linewidth=0.8)
        ax.axvline(0, color=INK, linewidth=0.8)
        ax.set_xlabel("x", fontweight="bold")
        ax.set_ylabel("y", fontweight="bold")
        ax.set_title(f"Maclaurin Approximation of {fname}", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ans = label.replace("^", " to the ") if "^" in label else label
        clean_ans = f"Degree-{deg} Maclaurin polynomial for {fname}"
        dists = _pick3(clean_ans, [
            f"Degree-{deg + 2} Maclaurin polynomial for {fname}",
            f"Degree-{max(1, deg - 1)} Maclaurin polynomial for {fname}",
            f"Tangent line approximation at x = 2 for {fname}",
            "Riemann sum approximation",
        ])
        prompt = f"The dashed red curve above is a Maclaurin polynomial (centered at $x = 0$) matching $f(x) = {fname}$ and its first {deg} derivatives at $x = 0$. Which approximation is plotted?"
        expl = f"Matching derivatives through order {deg} at $x = 0$ defines the {clean_ans} ({label})."
        qs.append(vq(slug, sk, 10, "taylor-polynomials-graphs", elo, prompt, clean_ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 9. AP Microeconomics (10): Per-Unit Tax & Deadweight Loss Diagrams
# ---------------------------------------------------------------------------
def build_micro_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-microeconomics"

    tax_cases = [
        (10, 50, 30, 1500), (6, 40, 20, 1500), (8, 60, 40, 1550), (12, 50, 35, 1550), (4, 80, 50, 1550),
        (10, 70, 50, 1600), (14, 40, 30, 1600), (6, 90, 60, 1600), (8, 50, 25, 1650), (16, 60, 45, 1650),
    ]
    for i, (tax, q1, q2, elo) in enumerate(tax_cases, 1):
        sk = f"mic-vis2-dwl-{i:02d}"
        fig, ax = _new_fig()
        p_eq = 30.0
        p_buy = p_eq + tax / 2.0
        p_sell = p_eq - tax / 2.0
        qs_arr = np.linspace(0, q1 * 1.35, 100)
        slope = (tax / 2.0) / (q1 - q2)
        ax.plot(qs_arr, p_eq + slope * (q1 - qs_arr), color=BLUE, linewidth=2.2, label="Demand")
        ax.plot(qs_arr, p_eq - slope * (q1 - qs_arr), color=RED, linewidth=2.2, label="Supply")
        ax.fill([q2, q2, q1], [p_sell, p_buy, p_eq], color=AMBER, alpha=0.35, label="Deadweight Loss")
        ax.plot([q2, q2], [p_sell, p_buy], color=INK, linewidth=2.0)
        ax.scatter([q1], [p_eq], color=INK, s=30, zorder=5)
        ax.set_xlim(0, q1 * 1.35)
        ax.set_xlabel("Quantity (Q)", fontweight="bold")
        ax.set_ylabel("Price (dollars)", fontweight="bold")
        ax.set_title(f"Per-Unit Excise Tax (t = {tax} dollars)", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        dwl = 0.5 * tax * (q1 - q2)
        rev = tax * q2
        ans = f"{dwl:g} dollars"
        dists = _pick3(ans, [f"{tax * (q1 - q2):g} dollars", f"{rev:g} dollars", f"{0.5 * rev:g} dollars", f"{dwl / 2:g} dollars", f"{dwl * 1.5:g} dollars"])
        prompt = f"A per-unit excise tax of {tax} dollars reduces equilibrium quantity from $Q_1 = {q1}$ to $Q_2 = {q2}$ as shown in the shaded triangle above. What is the deadweight loss (DWL) of the tax?"
        expl = f"Deadweight loss is the triangle area $\\frac{{1}}{{2}} \\times \\text{{tax}} \\times (Q_1 - Q_2) = \\frac{{1}}{{2}}({tax})({q1} - {q2}) = {dwl:g}$ dollars."
        qs.append(vq(slug, sk, 2, "tax-dwl-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 10. AP Macroeconomics (10): Money Market Shift Diagrams
# ---------------------------------------------------------------------------
def build_macro_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-macroeconomics"

    mm_cases = [
        ("ms_right", "Open-market purchase of bonds; nominal interest rate falls and investment rises",
         ["Open-market sale of bonds; nominal interest rate rises", "Increase in reserve requirement; nominal interest rate rises", "Decrease in money demand; nominal interest rate rises"], 1500),
        ("ms_left", "Open-market sale of bonds; nominal interest rate rises and investment falls",
         ["Open-market purchase of bonds; nominal interest rate falls", "Decrease in discount rate; nominal interest rate falls", "Increase in money supply; nominal interest rate falls"], 1500),
        ("md_right", "Higher price level or real GDP increases money demand, raising the nominal interest rate",
         ["Central bank buys bonds, lowering the nominal interest rate", "Lower real GDP reduces money demand and interest rates", "Money supply shifts left, lowering interest rates"], 1550),
        ("md_left", "Recession lowers real GDP and money demand, lowering the nominal interest rate",
         ["Higher inflation raises money demand and interest rates", "Central bank sells bonds, raising interest rates", "Money supply shifts right automatically"], 1550),
        ("ms_right", "Expansionary monetary policy shifts MS right, lowering the nominal interest rate",
         ["Contractionary monetary policy shifts MS left", "Contractionary fiscal policy shifts MD right", "Interest rate rises to curb inflation"], 1550),
        ("ms_left", "Contractionary monetary policy shifts MS left, raising the nominal interest rate",
         ["Expansionary monetary policy shifts MS right", "Nominal interest rate falls to stimulate AD", "Money demand shifts left"], 1550),
        ("md_right", "Crowding-out pressure: higher MD raises nominal interest rates",
         ["Nominal interest rates fall as MD shifts right", "MS shifts right to reduce bond prices", "Investment spending surges automatically"], 1600),
        ("ms_right", "Lower nominal interest rate raises bond prices and stimulates interest-sensitive AD",
         ["Higher nominal interest rate lowers bond prices", "Aggregate demand shifts left", "Money supply contracted sharply"], 1600),
        ("ms_left", "Higher nominal interest rate lowers bond prices and slows interest-sensitive AD",
         ["Lower nominal interest rate raises investment", "Aggregate demand shifts right", "Central bank bought government securities"], 1600),
        ("md_left", "Falling price level decreases transactions demand for money, reducing nominal interest rates",
         ["Rising price level increases money demand", "Nominal interest rate rises above equilibrium", "Central bank raised the reserve requirement"], 1650),
    ]
    for i, (mode, ans, dists, elo) in enumerate(mm_cases, 1):
        sk = f"mac-vis2-mm-{i:02d}"
        fig, ax = _new_fig()
        q_arr = np.linspace(10, 90, 100)
        md1 = 10.0 - 0.08 * q_arr
        ax.plot(q_arr, md1, color=BLUE, linewidth=2.3, label="MD1")
        ax.axvline(50, color=GREEN, linewidth=2.3, label="MS1")
        if mode == "ms_right":
            ax.axvline(70, color=RED, linestyle="--", linewidth=2.3, label="MS2 (shifted right)")
        elif mode == "ms_left":
            ax.axvline(30, color=RED, linestyle="--", linewidth=2.3, label="MS2 (shifted left)")
        elif mode == "md_right":
            ax.plot(q_arr, 12.0 - 0.08 * q_arr, color=RED, linestyle="--", linewidth=2.3, label="MD2 (shifted right)")
        else:
            ax.plot(q_arr, 8.0 - 0.08 * q_arr, color=RED, linestyle="--", linewidth=2.3, label="MD2 (shifted left)")
        ax.set_xlim(10, 90)
        ax.set_ylim(0, 12)
        ax.set_xlabel("Quantity of Money", fontweight="bold")
        ax.set_ylabel("Nominal Interest Rate (%)", fontweight="bold")
        ax.set_title(f"Money Market Diagram (Scenario {i})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        prompt = f"Examine Money Market Scenario {i} above. Which policy action or macroeconomic cause and interest-rate outcome BEST matches the shift?"
        expl = f"In the Money Market, shifting {'MS' if mode.startswith('ms') else 'MD'} produces: {ans}."
        qs.append(vq(slug, sk, 4, "money-market-graphs", elo, prompt, ans, dists, expl, img))
    return qs


# ---------------------------------------------------------------------------
# 11. AP Statistics (10): Sampling Distribution Spread (n1 vs n2) & t vs z Curves
# ---------------------------------------------------------------------------
def build_stats_extra() -> list[dict]:
    qs: list[dict] = []
    slug = "ap-statistics"

    # 5 Sampling distribution comparisons (n1 vs n2 -> narrower curve = larger n)
    sd_cases = [
        (16, 64, 1500), (25, 100, 1500), (9, 81, 1550), (36, 144, 1550), (20, 80, 1600),
    ]
    for i, (n1, n2, elo) in enumerate(sd_cases, 1):
        sk = f"stat-vis2-samp-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(35, 65, 300)
        s1 = 20 / math.sqrt(n1)
        s2 = 20 / math.sqrt(n2)
        y1 = (1 / (s1 * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((xs - 50) / s1) ** 2)
        y2 = (1 / (s2 * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((xs - 50) / s2) ** 2)
        ax.plot(xs, y1, color=BLUE, linewidth=2.2, label="Curve A (wider)")
        ax.plot(xs, y2, color=RED, linestyle="--", linewidth=2.3, label="Curve B (taller, narrower)")
        ax.set_xlabel("Sample Mean x-bar", fontweight="bold")
        ax.set_yticks([])
        ax.set_title(f"Sampling Distributions for n = {n1} vs n = {n2}", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8.5)
        img = _save_fig(fig, slug, sk)

        ans = f"Curve B corresponds to n = {n2} because larger sample size reduces standard error by sqrt(n)"
        dists = [
            f"Curve A corresponds to n = {n2} because larger samples are more spread out",
            "Both curves have the same standard deviation but different population means",
            f"Curve B corresponds to n = {n1} because smaller samples are always taller",
        ]
        prompt = f"The two sampling distributions of $\\bar{{x}}$ above come from the same population using sample sizes $n = {n1}$ and $n = {n2}$. Which curve represents $n = {n2}$ and why?"
        expl = f"Because $\\sigma_{{\\bar{{x}}}} = \\sigma / \\sqrt{{n}}$, the larger sample $n = {n2}$ produces half the spread (Curve B, taller and narrower)."
        qs.append(vq(slug, sk, 5, "sampling-dist-graphs", elo, prompt, ans, dists, expl, img))

    # 5 t-distribution (small df) vs Standard Normal z curves
    tz_cases = [
        (2, 1500), (3, 1550), (4, 1550), (5, 1600), (6, 1600),
    ]
    for i, (df_v, elo) in enumerate(tz_cases, 1):
        sk = f"stat-vis2-tz-{i:02d}"
        fig, ax = _new_fig()
        xs = np.linspace(-4.5, 4.5, 300)
        z_pdf = (1 / math.sqrt(2 * math.pi)) * np.exp(-0.5 * xs ** 2)
        # Student t density via gamma
        c_t = math.gamma((df_v + 1) / 2) / (math.sqrt(df_v * math.pi) * math.gamma(df_v / 2))
        t_pdf = c_t * ((1 + (xs ** 2) / df_v) ** (-(df_v + 1) / 2))
        ax.plot(xs, z_pdf, color=BLUE, linewidth=2.2, label="Curve 1 (higher peak, thinner tails)")
        ax.plot(xs, t_pdf, color=RED, linestyle="--", linewidth=2.2, label="Curve 2 (lower peak, heavier tails)")
        ax.set_xlabel("Test Statistic", fontweight="bold")
        ax.set_yticks([])
        ax.set_title(f"Standard Normal z vs. t-Distribution (df = {df_v})", fontsize=10, fontweight="bold", color=INK)
        ax.legend(frameon=False, fontsize=8)
        img = _save_fig(fig, slug, sk)

        ans = f"Curve 2 is the t-distribution (df = {df_v}) because estimating sigma with s adds tail variability"
        dists = [
            f"Curve 1 is the t-distribution (df = {df_v}) because t-curves have thinner tails than z",
            "Curve 2 is skewed right because df is small",
            "Both curves have identical critical values at 95% confidence",
        ]
        prompt = f"The graph above overlays the standard Normal $z$-distribution and a $t$-distribution with $\\text{{df}} = {df_v}$. Which curve is the $t$-distribution and why?"
        expl = f"A $t$-distribution with small $\\text{{df}} = {df_v}$ is symmetric around 0 with a lower peak and heavier tails (Curve 2) than $N(0, 1)$."
        qs.append(vq(slug, sk, 7, "t-vs-z-graphs", elo, prompt, ans, dists, expl, img))
    return qs


def _sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def write_visual_sql(out_path: Path, questions: list[dict]) -> None:
    lines = [
        "-- Seed 200 additional hard visual diagram/graph AP questions across 11 AP courses.",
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
        build_chem()
        + build_bio()
        + build_precalc()
        + build_phys1_extra()
        + build_cmech_extra()
        + build_cem_extra()
        + build_calc_ab_extra()
        + build_calc_bc_extra()
        + build_micro_extra()
        + build_macro_extra()
        + build_stats_extra()
    )
    assert len(questions) == 200, f"Expected 200, got {len(questions)}"
    assert len({item["seed_key"] for item in questions}) == 200, "Duplicate seed_key"
    seen_p: dict[str, str] = {}
    dups = []
    for item in questions:
        p_txt = item["prompt_md"]
        if p_txt in seen_p:
            dups.append((seen_p[p_txt], item["seed_key"], p_txt[:70]))
        seen_p[p_txt] = item["seed_key"]
    assert not dups, f"Duplicate prompt_md: {dups}"
    for item in questions:
        assert item["elo_rating"] >= 1450, f"Expected hard Elo>=1450: {item['seed_key']}"
        rendered = [plain_math(c["text"]) for c in item["choices_json"]]
        assert len(set(rendered)) == 4, f"Duplicate rendered choices: {item['seed_key']}"
        p = ROOT / item["image_url"]
        assert p.is_file() and p.stat().st_size > 1000, f"Missing PNG: {p}"
    print("VALIDATED 200 hard visual questions (100% Elo>=1450, 200 PNGs verified on disk)")
    write_visual_sql(OUT_SQL, questions)


if __name__ == "__main__":
    main()
