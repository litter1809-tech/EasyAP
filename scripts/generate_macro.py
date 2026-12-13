"""Generate and SymPy-verify 300 original AP Macroeconomics questions across all 6 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

import sympy as sp

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import fmt_val, make_frq, make_mcq, validate_batch, write_seed_sql

SLUG = "ap-macroeconomics"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213170500_seed_ap_macroeconomics_300.sql"


def mcq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl)


def frq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: sp.Expr | int | float, expl: str) -> dict:
    return make_frq(SLUG, sk, u, topic, elo, prompt, ans, expl)


# ---------------------------------------------------------------------------
# Unit 1: Basic Economic Concepts (50 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. Comparative advantage & opportunity cost on PPC (25: 20 mcq, 5 frq)
    ppc = [
        (10, 30, 1300, False), (12, 48, 1350, False), (15, 60, 1350, False), (20, 50, 1350, False),
        (25, 75, 1350, False), (16, 64, 1400, False), (18, 45, 1400, False), (24, 60, 1400, False),
        (30, 75, 1400, False), (14, 42, 1400, False), (22, 66, 1450, False), (28, 84, 1450, False),
        (12, 54, 1450, False), (15, 45, 1350, False), (20, 70, 1450, False), (32, 96, 1450, False),
        (18, 63, 1450, False), (24, 84, 1500, False), (36, 90, 1450, False), (40, 140, 1500, False),
        (10, 45, 1400, True), (16, 56, 1450, True), (20, 90, 1450, True), (12, 42, 1450, True), (25, 100, 1400, True),
    ]
    for i, (max_a, max_b, elo, is_frq) in enumerate(ppc, 1):
        oc = sp.Rational(max_b, max_a)
        prompt = (
            f"An economy with a linear PPC can produce at most ${max_a}$ units of Capital Goods "
            f"or ${max_b}$ units of Consumer Goods. What is the opportunity cost of $1$ unit of Capital Goods (in Consumer Goods)?"
        )
        expl = (
            f"Opportunity cost of 1 unit of Capital Goods is $\\frac{{\\text{{max Consumer}}}}{{\\text{{max Capital}}}}$. "
            f"Dividing ${max_b} / {max_a}$ gives ${sp.latex(oc)}$ Consumer Goods."
        )
        sk = f"macro-u1-ppc-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "opportunity-cost", elo, prompt + " Enter the exact numeric value (no units).", oc, expl))
        else:
            qs.append(mcq(sk, 1, "opportunity-cost", elo, prompt, fmt_val(oc),
                          [fmt_val(sp.Rational(max_a, max_b)), fmt_val(max_b - max_a), fmt_val(oc * 2)], expl))

    # 1B. Market equilibrium price/quantity (25)
    eqs = [
        (100, 2, 20, 2, 1350), (90, 1, 15, 2, 1350), (120, 3, 30, 3, 1400), (80, 2, 20, 1, 1350),
        (110, 2, 10, 3, 1400), (140, 4, 20, 2, 1400), (150, 3, 30, 3, 1400), (100, 3, 20, 1, 1400),
        (160, 2, 40, 4, 1450), (130, 3, 10, 3, 1400), (180, 4, 20, 4, 1450), (95, 2, 15, 2, 1400),
        (125, 3, 25, 2, 1450), (200, 5, 40, 3, 1450), (85, 2, 5, 2, 1400), (115, 2, 15, 3, 1450),
        (145, 3, 25, 3, 1450), (170, 4, 10, 4, 1500), (75, 1, 15, 2, 1400), (135, 2, 15, 4, 1450),
        (165, 3, 15, 2, 1500), (190, 4, 30, 4, 1500), (210, 6, 30, 4, 1500), (105, 2, 25, 2, 1450),
        (155, 3, 35, 3, 1500),
    ]
    for i, (a, b, c, d, elo) in enumerate(eqs, 1):
        q_star = sp.Rational(a - c, b + d)
        p_star = sp.simplify(c + d * q_star)
        prompt = f"In a market with inverse demand $P = {a} - {b}Q$ and inverse supply $P = {c} + {d}Q$, find the equilibrium price $P^*$ (in dollars)."
        expl = (
            f"Set demand equal to supply (${a} - {b}Q = {c} + {d}Q$) to get $Q^* = {sp.latex(q_star)}$, then substitute into either curve. "
            f"Thus $P^* = {sp.latex(p_star)}$ dollars."
        )
        qs.append(mcq(f"macro-u1-eq-{i:02d}", 1, "supply-demand", elo, prompt, fmt_val(p_star),
                      [fmt_val(q_star), fmt_val(sp.Rational(a + c, 2)), fmt_val(p_star + 5)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Economic Indicators and the Business Cycle (50 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Real GDP from Nominal GDP & GDP Deflator (20: 15 mcq, 5 frq)
    gdps = [
        (1200, 120, 1350, False), (1500, 125, 1350, False), (2200, 110, 1350, False), (1800, 150, 1400, False),
        (2400, 120, 1350, False), (2600, 130, 1400, False), (3500, 140, 1400, False), (1600, 160, 1400, False),
        (2700, 135, 1450, False), (3000, 125, 1400, False), (4200, 140, 1450, False), (3600, 120, 1400, False),
        (4500, 150, 1450, False), (3300, 110, 1400, False), (5200, 130, 1450, False),
        (1400, 140, 1400, True), (2500, 125, 1400, True), (3200, 160, 1450, True),
        (2800, 140, 1450, True), (4400, 110, 1450, True),
    ]
    for i, (nom, defl, elo, is_frq) in enumerate(gdps, 1):
        real_gdp = sp.Rational(nom * 100, defl)
        prompt = f"An economy has Nominal GDP of ${nom}$ billion dollars and a GDP deflator of ${defl}$. Find Real GDP (in billion dollars)."
        expl = (
            f"Real GDP adjusts Nominal GDP for price changes: $\\text{{Real GDP}} = \\frac{{\\text{{Nominal GDP}}}}{{\\text{{Deflator}}}} \\times 100$. "
            f"Substituting gives $\\frac{{{nom}}}{{{defl}}} \\times 100 = {sp.latex(real_gdp)}$ billion dollars."
        )
        sk = f"macro-u2-rgdp-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 2, "gdp-deflator", elo, prompt + " Enter the exact numeric value (no units).", real_gdp, expl))
        else:
            qs.append(mcq(sk, 2, "gdp-deflator", elo, prompt, fmt_val(real_gdp),
                          [fmt_val(sp.Rational(nom * defl, 100)), fmt_val(nom - defl), fmt_val(real_gdp + 100)], expl))

    # 2B. Unemployment Rate & Fisher Equation (30: hard!)
    unemps = [
        (8, 92, 1350), (10, 190, 1350), (12, 188, 1400), (15, 285, 1400), (6, 114, 1400),
        (9, 141, 1450), (14, 186, 1450), (7, 133, 1450), (16, 234, 1450), (18, 282, 1450),
        (5, 120, 1400), (11, 209, 1450), (20, 230, 1450), (15, 235, 1450), (24, 276, 1500),
    ]
    for i, (u_cnt, e_cnt, elo) in enumerate(unemps, 1):
        lf = u_cnt + e_cnt
        urate = sp.Rational(100 * u_cnt, lf)
        disc = 10 + i
        prompt = (
            f"A nation has ${e_cnt}$ million employed workers, ${u_cnt}$ million unemployed workers actively seeking jobs, "
            f"and ${disc}$ million discouraged workers. Find the official unemployment rate (in percent)."
        )
        expl = (
            f"Discouraged workers are excluded from the labor force; $u = \\frac{{\\text{{Unemployed}}}}{{\\text{{Employed}} + \\text{{Unemployed}}}} \\times 100$. "
            f"Here $u = \\frac{{{u_cnt}}}{{{lf}}} \\times 100 = {sp.latex(urate)}\\%$."
        )
        qs.append(mcq(f"macro-u2-unemp-{i:02d}", 2, "unemployment", elo, prompt, fmt_val(urate),
                      [fmt_val(sp.Rational(100 * (u_cnt + disc), lf + disc)), fmt_val(sp.Rational(100 * u_cnt, e_cnt)), fmt_val(urate + 2)], expl))

    # Fisher equation: r = i - pi (15)
    fishers = [
        (7, 3, 1350), (9, 4, 1350), (6, 2, 1350), (5, 8, 1450), (4, 6, 1450),
        (8, 5, 1400), (10, 3, 1400), (3, 5, 1450), (11, 4, 1400), (6, 9, 1500),
        (12, 7, 1400), (5, 2, 1350), (4, 7, 1500), (9, 6, 1400), (8, 11, 1500),
    ]
    for i, (nom_i, infl, elo) in enumerate(fishers, 1):
        real_r = sp.Integer(nom_i - infl)
        prompt = f"If the nominal interest rate is ${nom_i}\\%$ and expected inflation is ${infl}\\%$, what is the expected real interest rate (in percent)?"
        expl = (
            f"By the Fisher Equation, the real interest rate is $r = i - \\pi^e$. "
            f"Subtracting ${nom_i}\\% - {infl}\\%$ gives ${real_r}\\%$."
        )
        qs.append(mcq(f"macro-u2-fisher-{i:02d}", 2, "inflation-fisher", elo, prompt, fmt_val(real_r),
                      [fmt_val(nom_i + infl), fmt_val(infl - nom_i), fmt_val(nom_i)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: National Income and Price Determination (50 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Spending multiplier & Tax multiplier (30: 24 mcq, 6 frq)
    # MPC in {0.5, 0.6, 0.75, 0.8, 0.9}
    mult_cases = [
        (sp.Rational(4, 5), 200, "G", 1400, False), (sp.Rational(4, 5), 200, "T", 1450, False),
        (sp.Rational(3, 4), 120, "G", 1400, False), (sp.Rational(3, 4), 120, "T", 1450, False),
        (sp.Rational(9, 10), 500, "G", 1450, False), (sp.Rational(9, 10), 450, "T", 1500, False),
        (sp.Rational(1, 2), 100, "G", 1350, False), (sp.Rational(1, 2), 100, "T", 1400, False),
        (sp.Rational(3, 5), 150, "G", 1450, False), (sp.Rational(3, 5), 150, "T", 1500, False),
        (sp.Rational(4, 5), 400, "G", 1400, False), (sp.Rational(4, 5), 400, "T", 1500, False),
        (sp.Rational(3, 4), 240, "G", 1450, False), (sp.Rational(3, 4), 240, "T", 1500, False),
        (sp.Rational(9, 10), 900, "G", 1500, False), (sp.Rational(9, 10), 900, "T", 1550, False),
        (sp.Rational(4, 5), 600, "G", 1450, False), (sp.Rational(4, 5), 320, "T", 1500, False),
        (sp.Rational(3, 4), 360, "G", 1450, False), (sp.Rational(3, 4), 300, "T", 1500, False),
        (sp.Rational(3, 5), 250, "G", 1500, False), (sp.Rational(3, 5), 300, "T", 1550, False),
        (sp.Rational(1, 2), 180, "G", 1400, False), (sp.Rational(1, 2), 180, "T", 1450, False),
        (sp.Rational(4, 5), 500, "G", 1450, True), (sp.Rational(4, 5), 400, "T", 1500, True),
        (sp.Rational(3, 4), 200, "G", 1450, True), (sp.Rational(3, 4), 180, "T", 1500, True),
        (sp.Rational(9, 10), 700, "G", 1500, True), (sp.Rational(9, 10), 630, "T", 1550, True),
    ]
    for i, (mpc, gap, tool, elo, is_frq) in enumerate(mult_cases, 1):
        kg = sp.simplify(1 / (1 - mpc))
        kt = sp.simplify(mpc / (1 - mpc))
        if tool == "G":
            ans = sp.simplify(gap / kg)
            ask = "minimum increase in government spending (in billion dollars)"
            expl = (
                f"The spending multiplier is $k_G = \\frac{{1}}{{1 - MPC}} = {sp.latex(kg)}$. "
                f"To close a ${gap}$ billion dollar recessionary gap, $\\Delta G = {gap} / {sp.latex(kg)} = {sp.latex(ans)}$ billion dollars."
            )
            trap = sp.simplify(gap / kt)
        else:
            ans = sp.simplify(gap / kt)
            ask = "minimum lump-sum tax cut (in billion dollars)"
            expl = (
                f"The tax multiplier magnitude is $|k_T| = \\frac{{MPC}}{{1 - MPC}} = {sp.latex(kt)}$ (smaller than $k_G$ because part of a tax cut is saved). "
                f"Thus $|\\Delta T| = {gap} / {sp.latex(kt)} = {sp.latex(ans)}$ billion dollars."
            )
            trap = sp.simplify(gap / kg)
        prompt = (
            f"An economy with $MPC = {float(mpc)}$ has a recessionary gap of ${gap}$ billion dollars. "
            f"Assuming no crowding out, find the {ask} needed to restore full employment."
        )
        sk = f"macro-u3-mult-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 3, "fiscal-multipliers", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 3, "fiscal-multipliers", elo, prompt, fmt_val(ans),
                          [fmt_val(trap), fmt_val(gap), fmt_val(ans * 2)], expl))

    # 3B. Balanced budget multiplier: equal dG = dT = X -> dY = X (20: hard AP trap!)
    bb_vals = [10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 75, 80, 90, 100, 120, 150, 180, 200, 250, 300]
    mpcs = [sp.Rational(4, 5), sp.Rational(3, 4), sp.Rational(9, 10), sp.Rational(3, 5)]
    for i, d_val in enumerate(bb_vals, 1):
        mpc = mpcs[i % len(mpcs)]
        kg = sp.simplify(1 / (1 - mpc))
        ans = sp.Integer(d_val)
        prompt = (
            f"In an economy with $MPC = {float(mpc)}$, the government increases both government spending and lump-sum taxes "
            f"by ${d_val}$ billion dollars simultaneously. What is the net change in equilibrium real GDP (in billion dollars)?"
        )
        expl = (
            f"The balanced-budget multiplier is $k_G + k_T = \\frac{{1}}{{1 - MPC}} - \\frac{{MPC}}{{1 - MPC}} = 1$ regardless of $MPC$. "
            f"Thus real GDP increases by exactly ${d_val}$ billion dollars."
        )
        qs.append(mcq(f"macro-u3-balbud-{i:02d}", 3, "fiscal-multipliers", 1500 + (i % 3) * 50, prompt, fmt_val(ans),
                      ["0", fmt_val(d_val * kg), fmt_val(d_val * mpc)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Financial Sector (50 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Money multiplier & max increase in money supply from cash deposit vs Fed bond purchase (30: 24 mcq, 6 frq)
    # Deposit D with reserve ratio rr -> Excess reserves = D*(1 - rr), max NEW money = D*(1-rr)/rr
    # Fed open-market purchase B -> all B is excess reserves -> max NEW money = B/rr
    mm_cases = [
        (100, sp.Rational(1, 5), "deposit", 1450, False), (100, sp.Rational(1, 5), "fed", 1450, False),
        (200, sp.Rational(1, 10), "deposit", 1450, False), (200, sp.Rational(1, 10), "fed", 1450, False),
        (500, sp.Rational(1, 4), "deposit", 1450, False), (500, sp.Rational(1, 4), "fed", 1450, False),
        (400, sp.Rational(1, 5), "deposit", 1500, False), (400, sp.Rational(1, 5), "fed", 1450, False),
        (1000, sp.Rational(1, 10), "deposit", 1500, False), (1000, sp.Rational(1, 10), "fed", 1450, False),
        (300, sp.Rational(1, 4), "deposit", 1500, False), (300, sp.Rational(1, 4), "fed", 1450, False),
        (600, sp.Rational(1, 5), "deposit", 1500, False), (600, sp.Rational(1, 5), "fed", 1500, False),
        (800, sp.Rational(1, 8), "deposit", 1550, False), (800, sp.Rational(1, 8), "fed", 1500, False),
        (250, sp.Rational(1, 5), "deposit", 1500, False), (250, sp.Rational(1, 5), "fed", 1500, False),
        (1200, sp.Rational(1, 10), "deposit", 1550, False), (1200, sp.Rational(1, 10), "fed", 1500, False),
        (900, sp.Rational(1, 4), "deposit", 1550, False), (900, sp.Rational(1, 4), "fed", 1500, False),
        (1500, sp.Rational(1, 5), "deposit", 1550, False), (1500, sp.Rational(1, 5), "fed", 1550, False),
        (500, sp.Rational(1, 5), "deposit", 1500, True), (500, sp.Rational(1, 5), "fed", 1500, True),
        (400, sp.Rational(1, 4), "deposit", 1500, True), (400, sp.Rational(1, 4), "fed", 1500, True),
        (300, sp.Rational(1, 10), "deposit", 1550, True), (300, sp.Rational(1, 10), "fed", 1550, True),
    ]
    for i, (amt, rr, kind, elo, is_frq) in enumerate(mm_cases, 1):
        rr_pct = int(rr * 100)
        mult = sp.simplify(1 / rr)
        if kind == "deposit":
            er = sp.simplify(amt * (1 - rr))
            ans = sp.simplify(er * mult)
            prompt = (
                f"The required reserve ratio is ${rr_pct}\\%$, and banks hold no excess reserves. "
                f"A household deposits ${amt}$ dollars of cash into a checking account. "
                f"Find the maximum possible increase in the money supply (in dollars)."
            )
            expl = (
                f"A cash deposit is already in M1, so only excess reserves (${sp.latex(er)}$ dollars) create new money via $m = 1/rr = {sp.latex(mult)}$. "
                f"Maximum new money is ${sp.latex(er)} \\times {sp.latex(mult)} = {sp.latex(ans)}$ dollars."
            )
            trap = sp.simplify(amt * mult)
        else:
            ans = sp.simplify(amt * mult)
            prompt = (
                f"The required reserve ratio is ${rr_pct}\\%$, and banks hold no excess reserves. "
                f"The central bank buys ${amt}$ dollars in government bonds from commercial banks. "
                f"Find the maximum possible increase in the money supply (in dollars)."
            )
            expl = (
                f"An open-market bond purchase creates ${amt}$ dollars of new excess reserves with money multiplier $m = 1/rr = {sp.latex(mult)}$. "
                f"Maximum money supply increase is ${amt} \\times {sp.latex(mult)} = {sp.latex(ans)}$ dollars."
            )
            trap = sp.simplify(amt * (1 - rr) * mult)
        sk = f"macro-u4-mm-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 4, "money-multiplier", elo, prompt + " Enter the exact numeric value (no units).", ans, expl))
        else:
            qs.append(mcq(sk, 4, "money-multiplier", elo, prompt, fmt_val(ans),
                          [fmt_val(trap), fmt_val(amt), fmt_val(amt * (1 - rr))], expl))

    # 4B. Bank T-account excess reserves (20)
    t_cases = [
        (1000, 10, 150, 1350), (2000, 20, 500, 1400), (5000, 10, 800, 1400), (4000, 25, 1200, 1450),
        (3000, 10, 450, 1400), (6000, 20, 1500, 1450), (2500, 20, 700, 1400), (8000, 10, 1100, 1450),
        (1500, 20, 400, 1400), (10000, 15, 2000, 1450), (4500, 20, 1000, 1450), (7000, 10, 950, 1450),
        (3500, 20, 900, 1450), (9000, 10, 1300, 1450), (5500, 20, 1400, 1500), (12000, 25, 3600, 1500),
        (6500, 10, 850, 1450), (8500, 20, 2100, 1500), (7500, 20, 1900, 1500), (15000, 10, 2200, 1500),
    ]
    for i, (dep, rr_pct, tot_res, elo) in enumerate(t_cases, 1):
        req = sp.Rational(dep * rr_pct, 100)
        exc = sp.simplify(tot_res - req)
        prompt = (
            f"A commercial bank holds ${dep}$ dollars in demand deposits and ${tot_res}$ dollars in total reserves. "
            f"If the required reserve ratio is ${rr_pct}\\%$, what are the bank's excess reserves (in dollars)?"
        )
        expl = (
            f"Required reserves are ${rr_pct}\\% \\times {dep} = {sp.latex(req)}$ dollars; subtract from total reserves. "
            f"Excess reserves equal ${tot_res} - {sp.latex(req)} = {sp.latex(exc)}$ dollars."
        )
        qs.append(mcq(f"macro-u4-taccount-{i:02d}", 4, "banking-reserves", elo, prompt, fmt_val(exc),
                      [fmt_val(req), fmt_val(tot_res), fmt_val(tot_res + req)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 5: Long-Run Consequences of Stabilization Policies (50 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []

    # 5A. Quantity Theory of Money: M * V = P * Y (30: 24 mcq, 6 frq)
    qtm_cases = [
        (500, 4, 1000, 1350, False), (600, 5, 1500, 1400, False), (400, 3, 600, 1350, False),
        (800, 4, 1600, 1400, False), (1000, 5, 2500, 1400, False), (750, 4, 1500, 1400, False),
        (900, 3, 900, 1400, False), (1200, 5, 2000, 1450, False), (500, 6, 1500, 1400, False),
        (1500, 4, 3000, 1450, False), (300, 5, 500, 1400, False), (700, 6, 1400, 1450, False),
        (1100, 4, 2200, 1450, False), (1400, 5, 3500, 1450, False), (1600, 3, 1200, 1450, False),
        (2000, 4, 1600, 1500, False), (1800, 5, 3000, 1500, False), (2400, 3, 1800, 1500, False),
        (2500, 4, 2000, 1500, False), (3000, 5, 5000, 1500, False), (600, 6, 900, 1450, False),
        (800, 5, 1000, 1450, False), (1200, 4, 1600, 1450, False), (1500, 6, 3000, 1500, False),
        (500, 5, 1250, 1450, True), (900, 4, 1800, 1450, True), (1200, 3, 900, 1450, True),
        (1000, 6, 2000, 1500, True), (2000, 5, 2500, 1500, True), (1600, 4, 3200, 1500, True),
    ]
    for i, (M, V, Y, elo, is_frq) in enumerate(qtm_cases, 1):
        P = sp.Rational(M * V, Y)
        prompt = f"Using the Quantity Theory of Money ($MV = PY$), if money supply $M = {M}$, velocity $V = {V}$, and real output $Y = {Y}$, find the price level $P$."
        expl = (
            f"Solve $MV = PY$ for $P = \\frac{{MV}}{{Y}}$. "
            f"Substituting gives $P = \\frac{{({M})({V})}}{{{Y}}} = {sp.latex(P)}$."
        )
        sk = f"macro-u5-qtm-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 5, "quantity-theory", elo, prompt + " Enter the exact numeric value.", P, expl))
        else:
            qs.append(mcq(sk, 5, "quantity-theory", elo, prompt, fmt_val(P),
                          [fmt_val(sp.Rational(Y, M * V)), fmt_val(M * V), fmt_val(P * 2)], expl))

    # 5B. Phillips Curve & Crowding Out (20: hard conceptual/analytical)
    u5_concepts = [
        ("srpc-ad", 1450, "An increase in aggregate demand (AD) in the short run causes what movement on the Short-Run Phillips Curve (SRPC)?",
         "Movement up and to the left along the SRPC (higher inflation, lower unemployment)",
         ["Rightward shift of the entire SRPC", "Movement down and to the right along the SRPC", "Leftward shift of the LRPC"]),
        ("srpc-sras", 1500, "A negative supply shock (such as a sharp spike in oil prices) causes what change on the Phillips Curve graph?",
         "The SRPC shifts rightward (higher inflation and higher unemployment simultaneously)",
         ["Movement up and to the left along the SRPC", "The SRPC shifts leftward", "The LRPC shifts leftward"]),
        ("lrpc", 1450, "If the central bank expands the money supply permanently while the economy is already at full employment, what happens in the long run?",
         "Inflation rises while unemployment returns to the natural rate along the vertical LRPC",
         ["Unemployment stays permanently below the natural rate", "Real GDP grows permanently faster", "The LRPC shifts rightward"]),
        ("crowd-out", 1500, "Deficit-financed expansionary fiscal policy increases government borrowing in the loanable funds market. What is the crowding-out effect?",
         "Higher real interest rates reduce private investment spending, partially offsetting the increase in AD and slowing long-run growth",
         ["Lower real interest rates stimulate private investment", "The money supply expands automatically", "SRAS shifts rightward immediately"]),
        ("stagflation-pol", 1550, "Why does stagflation (leftward SRAS shift) pose a dilemma for stabilization policy?",
         "Expansionary policy reduces unemployment but worsens inflation, while contractionary policy curbs inflation but raises unemployment",
         ["Monetary policy cannot shift AD during stagflation", "Fiscal policy always shifts SRAS rightward", "Nominal interest rates become negative"]),
        ("debt-vs-def", 1400, "If a country has a national debt of 500 billion dollars and runs a budget deficit of 40 billion dollars this year, what is its new national debt?",
         "540 billion dollars", ["460 billion dollars", "40 billion dollars", "500 billion dollars"]),
        ("auto-stab", 1450, "Which pair represents automatic stabilizers that dampen recessions without new legislation?",
         "Progressive income taxes and unemployment insurance", ["Open-market bond purchases and discount rate cuts", "Tariffs and import quotas", "Balanced-budget constitutional amendments"]),
        ("long-run-self", 1500, "Without policy intervention, how does an economy with a recessionary gap self-correct in the long run?",
         "Nominal wages and input prices fall, shifting SRAS rightward until output returns to potential GDP at a lower price level",
         ["AD shifts rightward automatically", "LRAS shifts leftward to meet AD", "Nominal wages rise, shifting SRAS leftward"]),
        ("growth-lr", 1450, "Which policy most directly shifts both the Long-Run Aggregate Supply (LRAS) curve and the PPC outward?",
         "Tax credits that increase private investment in physical capital and worker training",
         ["Increasing the required reserve ratio", "Raising transfer payments without capital investment", "Selling government bonds on the open market"]),
        ("exp-infl", 1500, "If workers and firms raise their expected inflation rate by 3 percentage points, what happens to the SRPC?",
         "The SRPC shifts upward/rightward by 3 percentage points",
         ["The SRPC shifts downward/leftward by 3 percentage points", "Movement occurs down along the existing SRPC", "The LRPC becomes horizontal"]),
    ]
    for i, (slug, elo, prompt, ans, dists) in enumerate(u5_concepts, 1):
        qs.append(mcq(f"macro-u5-pol-{i:02d}", 5, "phillips-stabilization", elo, prompt, ans, dists, f"Macroeconomic principle: {ans}."))

    # 10 quantitative Rule of 70 / real GDP growth items
    growths = [(2, 1350), (5, 1350), (7, 1350), (10, 1350), (14, 1400), (4, 1400), (3.5, 1450), (2.5, 1450), (1, 1350), (20, 1400)]
    for i, (g_rate, elo) in enumerate(growths, 1):
        yrs = sp.simplify(sp.Rational(70, 1) / sp.nsimplify(g_rate, rational=True))
        prompt = f"Using the Rule of 70, approximately how many years will it take an economy's real GDP per capita to double if it grows at ${g_rate}\\%$ per year?"
        expl = (
            f"The Rule of 70 approximates doubling time as $\\frac{{70}}{{\\text{{growth rate in \\%}}}}$. "
            f"Dividing $70 / {g_rate}$ gives ${sp.latex(yrs)}$ years."
        )
        qs.append(mcq(f"macro-u5-rule70-{i:02d}", 5, "economic-growth", elo, prompt, fmt_val(yrs),
                      [fmt_val(yrs * 2), fmt_val(yrs / 2), fmt_val(sp.nsimplify(100 / g_rate, rational=True))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 6: Open Economy: International Trade and Finance (50 questions)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []

    # 6A. Balance of Payments: Current Account + Capital/Financial Account = 0 (25: 20 mcq, 5 frq)
    bop = [
        (300, 420, 20, -10, 1400, False), (500, 450, -30, 10, 1400, False),
        (250, 310, 15, -5, 1450, False), (600, 720, 40, -20, 1450, False),
        (400, 350, -20, -10, 1450, False), (350, 480, 30, -10, 1450, False),
        (700, 620, -15, -5, 1450, False), (200, 290, 25, -15, 1500, False),
        (550, 600, 10, -20, 1500, False), (800, 950, 50, -25, 1500, False),
        (450, 400, -10, -15, 1450, False), (320, 390, 20, -10, 1450, False),
        (650, 580, -25, -5, 1500, False), (280, 360, 10, -10, 1500, False),
        (750, 820, 35, -15, 1500, False), (420, 370, -15, -10, 1500, False),
        (520, 610, 25, -15, 1500, False), (680, 620, -20, -10, 1500, False),
        (900, 1050, 40, -20, 1550, False), (380, 440, 15, -5, 1500, False),
        (400, 500, 20, -10, 1450, True), (600, 540, -10, -10, 1450, True),
        (300, 380, 30, -10, 1500, True), (500, 620, 20, -20, 1500, True), (700, 650, -20, -10, 1500, True),
    ]
    for i, (exp, imp, net_inc, net_tr, elo, is_frq) in enumerate(bop, 1):
        ca = sp.Integer(exp - imp + net_inc + net_tr)
        cfa = sp.Integer(-ca)
        prompt = (
            f"A country reports exports of ${exp}$, imports of ${imp}$, net investment income of ${net_inc}$, "
            f"and net transfers of ${net_tr}$ (all in billion dollars). "
            f"Find the balance of the Capital and Financial Account (in billion dollars)."
        )
        expl = (
            f"Current Account = $X - M + \\text{{Net Income}} + \\text{{Net Transfers}} = {ca}$ billion dollars, and $CA + CFA = 0$. "
            f"Therefore the Capital and Financial Account must equal ${cfa}$ billion dollars."
        )
        sk = f"macro-u6-bop-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 6, "balance-of-payments", elo, prompt + " Enter the exact numeric value (no units).", cfa, expl))
        else:
            qs.append(mcq(sk, 6, "balance-of-payments", elo, prompt, fmt_val(cfa),
                          [fmt_val(ca), fmt_val(exp - imp), fmt_val(imp - exp)], expl))

    # 6B. Exchange rates & FOREX policy chains (25: hard!)
    fx_rates = [
        (2, 100, 1350), (4, 80, 1350), (5, 150, 1400), (8, 200, 1400), (10, 250, 1400),
        (2, 180, 1350), (4, 120, 1400), (5, 220, 1400), (8, 320, 1450), (10, 450, 1400),
        (3, 90, 1400), (6, 180, 1400), (12, 360, 1450), (15, 300, 1450), (20, 500, 1450),
    ]
    for i, (rate, foreign_price, elo) in enumerate(fx_rates, 1):
        usd_price = sp.Rational(foreign_price, rate)
        prompt = (
            f"If the exchange rate is $1\\text{{ USD}} = {rate}\\text{{ pesos}}$, how much does a good priced at ${foreign_price}$ pesos cost in US dollars?"
        )
        expl = (
            f"Convert foreign currency to US dollars by dividing by the peso-per-dollar rate. "
            f"${foreign_price} / {rate} = {sp.latex(usd_price)}$ US dollars."
        )
        qs.append(mcq(f"macro-u6-fxconv-{i:02d}", 6, "exchange-rates", elo, prompt, fmt_val(usd_price),
                      [fmt_val(foreign_price * rate), fmt_val(usd_price * 2), fmt_val(usd_price + rate)], expl))

    forex_chains = [
        ("ir-up", 1500, "Real interest rates in the United States rise relative to Europe. What happens to the US dollar and US net exports?",
         "Financial capital flows into the US, the dollar appreciates, and US net exports decrease",
         ["The dollar depreciates and US net exports increase", "Financial capital leaves the US and the dollar appreciates", "The dollar appreciates and US net exports increase"]),
        ("infl-up", 1500, "Inflation in Japan rises sharply relative to the United States. In the FOREX market, what happens to the Japanese yen?",
         "Demand for yen falls and supply of yen rises, causing the yen to depreciate",
         ["The yen appreciates because Japanese goods are cheaper", "Demand for yen rises and the yen appreciates", "Exchange rates are unaffected by relative inflation"]),
        ("exp-mon", 1550, "The Federal Reserve conducts expansionary monetary policy, lowering US real interest rates. How does this affect the dollar and AD via net exports?",
         "Capital outflows depreciate the dollar, making US exports cheaper and reinforcing the rightward shift in AD",
         ["Capital inflows appreciate the dollar and reduce net exports", "The dollar appreciates, shifting AD leftward", "Net exports are unaffected by interest rates"]),
        ("exp-fisc", 1550, "Deficit-financed expansionary fiscal policy raises US real interest rates. How does the international sector affect the fiscal stimulus?",
         "Capital inflows appreciate the dollar, reducing net exports and partially offsetting the fiscal expansion",
         ["Capital outflows depreciate the dollar, amplifying the stimulus", "US exports surge as the dollar appreciates", "The current account moves into surplus"]),
        ("tariff-fx", 1550, "If Country A imposes a broad tariff on imports from Country B, what happens to Country A's currency in a flexible exchange-rate system?",
         "Supply of Country A's currency in FOREX decreases, causing Country A's currency to appreciate",
         ["Country A's currency depreciates", "Demand for Country B's currency increases", "Country A's currency value cannot change"]),
        ("taste-fx", 1450, "European consumers sharply increase their demand for American-made software. What happens in the market for US dollars?",
         "Demand for US dollars shifts right, causing the dollar to appreciate",
         ["Supply of US dollars shifts right, causing the dollar to depreciate", "Demand for US dollars shifts left", "The euro appreciates against the dollar"]),
        ("gdp-imp", 1500, "Country X enters a strong economic boom with rising real incomes. How does this affect Country X's imports and currency?",
         "Imports rise, increasing the supply of Country X's currency in FOREX and causing it to depreciate",
         ["Imports fall and Country X's currency appreciates", "Exports rise and Country X's currency appreciates", "Current account moves into surplus"]),
        ("dep-nx", 1450, "When the Mexican peso depreciates against the US dollar, how are US tourists and US exporters affected?",
         "US travel to Mexico becomes cheaper, while US exports to Mexico become more expensive",
         ["US travel to Mexico becomes more expensive", "US exports to Mexico become cheaper and surge", "Both US imports and exports fall to zero"]),
        ("ca-deficit", 1500, "A nation runs a persistent Current Account deficit under floating exchange rates. What must be true of its Capital and Financial Account?",
         "It runs a matching Capital and Financial Account surplus (net financial capital inflow)",
         ["It also runs a Capital and Financial Account deficit", "Its central bank must hold zero reserves", "Its real GDP must be negative"]),
        ("peg-fx", 1550, "If a central bank wants to prevent its currency from appreciating under a fixed exchange rate, what must it do in the FOREX market?",
         "Sell its own currency and buy foreign reserves",
         ["Buy its own currency using foreign reserves", "Raise domestic real interest rates sharply", "Impose higher tariffs on all imports"]),
    ]
    for i, (slug, elo, prompt, ans, dists) in enumerate(forex_chains, 1):
        qs.append(mcq(f"macro-u6-fxchain-{i:02d}", 6, "forex-market", elo, prompt, ans, dists, f"Open-economy link: {ans}."))

    return qs


def main() -> None:
    questions = (
        build_unit1()
        + build_unit2()
        + build_unit3()
        + build_unit4()
        + build_unit5()
        + build_unit6()
    )
    validate_batch(questions, expected_count=300, expected_units=6, min_hard=290)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 SymPy-verified, CED-aligned AP Macroeconomics questions across all 6 units.",
        questions,
    )


if __name__ == "__main__":
    main()
