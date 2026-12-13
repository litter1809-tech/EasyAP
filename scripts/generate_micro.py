"""Generate and SymPy-verify 300 original AP Microeconomics questions across all 6 CED units."""

from __future__ import annotations

import sys
from pathlib import Path

import sympy as sp

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import fmt_val, make_frq, make_mcq, validate_batch, write_seed_sql

SLUG = "ap-microeconomics"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213165500_seed_ap_microeconomics_300.sql"


def mcq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl)


def frq(sk: str, u: int, topic: str, elo: int, prompt: str, ans: sp.Expr | int | float, expl: str) -> dict:
    return make_frq(SLUG, sk, u, topic, elo, prompt, ans, expl)


# ---------------------------------------------------------------------------
# Unit 1: Basic Economic Concepts (50 questions)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []

    # 1A. Opportunity cost on linear PPC (25: 20 mcq, 5 frq)
    ppc_cases = [
        (20, 60, 1300, False), (15, 45, 1350, False), (12, 48, 1350, False), (25, 100, 1350, False),
        (30, 90, 1350, False), (18, 54, 1400, False), (24, 60, 1400, False), (16, 40, 1400, False),
        (20, 50, 1400, False), (32, 80, 1450, False), (14, 35, 1450, False), (28, 70, 1450, False),
        (10, 35, 1450, False), (18, 45, 1450, False), (22, 55, 1500, False), (15, 60, 1400, False),
        (24, 72, 1400, False), (36, 90, 1450, False), (12, 30, 1450, False), (40, 100, 1500, False),
        (10, 40, 1350, True), (16, 48, 1400, True), (20, 70, 1450, True), (12, 54, 1450, True), (25, 75, 1400, True),
    ]
    for i, (max_x, max_y, elo, is_frq) in enumerate(ppc_cases, 1):
        oc_x = sp.Rational(max_y, max_x)
        prompt = (
            f"A country with a linear production possibilities curve (PPC) can produce at most ${max_x}$ units of Good X "
            f"or at most ${max_y}$ units of Good Y. What is the opportunity cost of producing $1$ unit of Good X (in units of Good Y)?"
        )
        expl = (
            f"On a linear PPC, the opportunity cost of 1 unit of Good X is $\\frac{{\\text{{max }}Y}}{{\\text{{max }}X}}$. "
            f"Dividing ${max_y} / {max_x}$ gives ${sp.latex(oc_x)}$ units of Good Y."
        )
        sk = f"micro-u1-ppc-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 1, "opportunity-cost", elo, prompt + " Enter the exact numeric value (no units).", oc_x, expl))
        else:
            qs.append(mcq(sk, 1, "opportunity-cost", elo, prompt, fmt_val(oc_x),
                          [fmt_val(sp.Rational(max_x, max_y)), fmt_val(max_y - max_x), fmt_val(oc_x * 2)], expl))

    # 1B. Marginal utility per dollar (utility maximization) (25: hard!)
    # MU_x / P_x = MU_y / P_y -> find MU_y needed for equilibrium
    util_cases = [
        (20, 4, 6, 1350), (30, 5, 8, 1350), (24, 3, 5, 1400), (40, 8, 6, 1400),
        (36, 4, 7, 1400), (28, 7, 9, 1450), (45, 5, 4, 1400), (50, 10, 7, 1450),
        (32, 4, 6, 1400), (60, 12, 9, 1450), (42, 6, 5, 1450), (48, 8, 10, 1450),
        (54, 9, 7, 1500), (64, 8, 5, 1450), (35, 5, 8, 1450), (72, 12, 11, 1500),
        (27, 3, 4, 1450), (44, 4, 6, 1500), (56, 7, 9, 1500), (63, 9, 8, 1500),
        (80, 10, 6, 1450), (90, 15, 8, 1500), (49, 7, 5, 1500), (84, 12, 9, 1550),
        (96, 8, 5, 1550),
    ]
    for i, (mux, px, py, elo) in enumerate(util_cases, 1):
        muy = sp.Rational(mux * py, px)
        prompt = (
            f"A consumer spends all income on Goods X and Y ($P_X = {px}$, $P_Y = {py}$). "
            f"At the utility-maximizing bundle, $MU_X = {mux}$ utils. What must $MU_Y$ equal (in utils)?"
        )
        expl = (
            f"Utility maximization requires equal marginal utility per dollar: $\\frac{{MU_X}}{{P_X}} = \\frac{{MU_Y}}{{P_Y}}$. "
            f"Solving $\\frac{{{mux}}}{{{px}}} = \\frac{{MU_Y}}{{{py}}}$ gives $MU_Y = {sp.latex(muy)}$ utils."
        )
        qs.append(mcq(f"micro-u1-util-{i:02d}", 1, "consumer-choice", elo, prompt, fmt_val(muy),
                      [fmt_val(mux), fmt_val(sp.Rational(mux * px, py)), fmt_val(sp.Rational(mux, px))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 2: Supply and Demand (50 questions)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []

    # 2A. Market equilibrium & Consumer/Producer Surplus (25: 20 mcq, 5 frq)
    # Demand: P = a - b*Q, Supply: P = c + d*Q -> Q* = (a-c)/(b+d), P* = c + d*Q*, CS = 1/2*(a - P*)*Q*
    eq_cases = [
        (100, 2, 20, 2, 1350, False), (80, 1, 20, 2, 1350, False), (120, 3, 30, 3, 1400, False),
        (90, 2, 10, 2, 1350, False), (110, 2, 10, 3, 1400, False), (140, 4, 20, 2, 1450, False),
        (60, 1, 12, 3, 1400, False), (150, 3, 30, 3, 1400, False), (100, 3, 20, 1, 1450, False),
        (160, 2, 40, 4, 1450, False), (70, 2, 10, 1, 1400, False), (130, 3, 10, 3, 1450, False),
        (180, 4, 20, 4, 1450, False), (95, 2, 15, 2, 1450, False), (125, 3, 25, 2, 1500, False),
        (200, 5, 40, 3, 1500, False), (85, 2, 5, 2, 1450, False), (115, 2, 15, 3, 1500, False),
        (145, 3, 25, 3, 1500, False), (170, 4, 10, 4, 1550, False),
        (100, 2, 10, 1, 1400, True), (90, 1, 18, 2, 1400, True), (120, 2, 20, 3, 1450, True),
        (150, 4, 30, 2, 1450, True), (80, 2, 20, 1, 1450, True),
    ]
    for i, (a, b, c, d, elo, is_frq) in enumerate(eq_cases, 1):
        q_star = sp.Rational(a - c, b + d)
        p_star = sp.simplify(c + d * q_star)
        cs = sp.simplify(sp.Rational(1, 2) * (a - p_star) * q_star)
        prompt = (
            f"A competitive market has inverse demand $P = {a} - {b}Q$ and inverse supply $P = {c} + {d}Q$. "
            f"Find the consumer surplus (in dollars) at market equilibrium."
        )
        expl = (
            f"Set demand equal to supply to find $Q^* = {sp.latex(q_star)}$ and $P^* = {sp.latex(p_star)}$, then compute $CS = \\frac{{1}}{{2}}(P_{{max}} - P^*)Q^*$. "
            f"Here $CS = \\frac{{1}}{{2}}({a} - {sp.latex(p_star)})({sp.latex(q_star)}) = {sp.latex(cs)}$."
        )
        sk = f"micro-u2-cs-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 2, "market-equilibrium", elo, prompt + " Enter the exact numeric value (no dollar sign).", cs, expl))
        else:
            ps = sp.simplify(sp.Rational(1, 2) * (p_star - c) * q_star)
            qs.append(mcq(sk, 2, "market-equilibrium", elo, prompt, fmt_val(cs),
                          [fmt_val(cs * 2), fmt_val(p_star * q_star), fmt_val(ps if ps != cs else cs + q_star)], expl))

    # 2B. Per-unit excise tax: Deadweight Loss (25: hard AP classic!)
    # Demand P = a - bQ, Supply P = c + dQ, tax = t -> Q_t = (a - c - t)/(b + d), DWL = 1/2 * t * (Q* - Q_t) = t^2 / (2*(b+d))
    tax_cases = [
        (100, 2, 20, 2, 12, 1450), (80, 1, 20, 3, 16, 1450), (120, 3, 30, 3, 18, 1500),
        (90, 2, 10, 3, 20, 1500), (110, 1, 10, 4, 10, 1450), (140, 4, 20, 2, 24, 1500),
        (100, 3, 20, 2, 15, 1500), (150, 2, 30, 2, 16, 1500), (130, 3, 10, 3, 12, 1500),
        (160, 4, 40, 4, 32, 1550), (90, 1, 10, 1, 8, 1450), (120, 2, 20, 2, 20, 1500),
        (140, 3, 20, 1, 16, 1500), (110, 2, 30, 3, 25, 1550), (180, 5, 20, 3, 24, 1550),
        (100, 1, 20, 1, 10, 1450), (125, 2, 25, 3, 15, 1500), (150, 3, 30, 2, 20, 1550),
        (170, 4, 10, 4, 16, 1550), (200, 5, 40, 5, 30, 1600), (85, 1, 5, 3, 12, 1500),
        (135, 2, 15, 4, 18, 1550), (165, 3, 15, 2, 25, 1600), (190, 4, 30, 4, 24, 1600),
        (210, 6, 30, 4, 40, 1650),
    ]
    for i, (a, b, c, d, tax, elo) in enumerate(tax_cases, 1):
        q_star = sp.Rational(a - c, b + d)
        q_tax = sp.Rational(a - c - tax, b + d)
        dwl = sp.simplify(sp.Rational(1, 2) * tax * (q_star - q_tax))
        rev = sp.simplify(tax * q_tax)
        prompt = (
            f"A competitive market has inverse demand $P = {a} - {b}Q$ and inverse supply $P = {c} + {d}Q$. "
            f"The government imposes a per-unit excise tax of ${tax}$. Find the resulting deadweight loss (in dollars)."
        )
        expl = (
            f"The excise tax reduces equilibrium quantity from $Q^* = {sp.latex(q_star)}$ to $Q_t = {sp.latex(q_tax)}$, creating $DWL = \\frac{{1}}{{2}} t (Q^* - Q_t)$. "
            f"Substituting gives $DWL = \\frac{{1}}{{2}}({tax})({sp.latex(q_star - q_tax)}) = {sp.latex(dwl)}$."
        )
        qs.append(mcq(f"micro-u2-dwl-{i:02d}", 2, "taxes-dwl", elo, prompt, fmt_val(dwl),
                      [fmt_val(dwl * 2), fmt_val(rev), fmt_val(q_star - q_tax)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 3: Production, Cost, and Perfect Competition (50 questions)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []

    # 3A. Perfect competition profit maximization: P = MC -> Q*, profit = P*Q* - TC(Q*) (25: 20 mcq, 5 frq)
    # TC(Q) = fc + b*Q + c*Q^2 -> MC = b + 2*c*Q -> Q* = (P - b)/(2*c)
    pc_cases = [
        (50, 10, 2, 30, 1400, False), (40, 8, 1, 20, 1400, False), (60, 12, 2, 36, 1450, False),
        (100, 10, 3, 40, 1450, False), (30, 6, 1, 18, 1400, False), (80, 14, 2, 38, 1450, False),
        (75, 5, 2, 29, 1450, False), (90, 10, 1, 26, 1450, False), (45, 4, 2, 24, 1450, False),
        (120, 16, 3, 46, 1500, False), (55, 8, 2, 28, 1450, False), (70, 10, 2, 34, 1450, False),
        (85, 6, 3, 36, 1500, False), (65, 12, 1, 24, 1450, False), (110, 14, 2, 42, 1500, False),
        (95, 8, 2, 32, 1500, False), (40, 10, 3, 40, 1500, False), (130, 12, 4, 52, 1550, False),
        (150, 10, 2, 38, 1550, False), (105, 6, 2, 30, 1500, False),
        (50, 10, 1, 24, 1450, True), (60, 8, 2, 32, 1450, True), (80, 12, 2, 36, 1500, True),
        (40, 6, 1, 22, 1450, True), (90, 10, 2, 34, 1500, True),
    ]
    for i, (fc, b, c, P, elo, is_frq) in enumerate(pc_cases, 1):
        q_star = sp.Rational(P - b, 2 * c)
        tc = sp.simplify(fc + b * q_star + c * q_star**2)
        profit = sp.simplify(P * q_star - tc)
        prompt = (
            f"A perfectly competitive firm faces market price $P = {P}$ and has total cost $TC(Q) = {fc} + {b}Q + {c}Q^2$ "
            f"(so $MC = {b} + {2 * c}Q$). Find the firm's maximum economic profit (in dollars)."
        )
        expl = (
            f"Set $P = MC$ (${P} = {b} + {2 * c}Q$) to find $Q^* = {sp.latex(q_star)}$, then compute $\\pi = P Q^* - TC(Q^*)$. "
            f"With $TR = {sp.latex(P * q_star)}$ and $TC = {sp.latex(tc)}$, profit is ${sp.latex(profit)}$."
        )
        sk = f"micro-u3-pc-prof-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 3, "perfect-competition", elo, prompt + " Enter the exact numeric value (no dollar sign).", profit, expl))
        else:
            qs.append(mcq(sk, 3, "perfect-competition", elo, prompt, fmt_val(profit),
                          [fmt_val(profit + fc), fmt_val(P * q_star), fmt_val(-fc)], expl))

    # 3B. Long-run competitive equilibrium price: P_LR = min ATC (25: hard!)
    # TC(Q) = fc + b*Q + c*Q^2 -> ATC = fc/Q + b + c*Q -> min at Q = sqrt(fc/c), P_LR = b + 2*sqrt(fc*c)
    lr_cases = [
        (16, 10, 1, 1450), (36, 8, 1, 1450), (64, 12, 1, 1450), (25, 15, 1, 1450),
        (49, 6, 1, 1500), (81, 14, 1, 1500), (100, 20, 1, 1500), (144, 5, 1, 1500),
        (32, 10, 2, 1500), (50, 12, 2, 1500), (72, 8, 2, 1550), (98, 14, 2, 1550),
        (18, 6, 2, 1500), (128, 10, 2, 1550), (27, 9, 3, 1550), (48, 11, 3, 1550),
        (75, 15, 3, 1550), (108, 7, 3, 1600), (12, 10, 3, 1550), (147, 5, 3, 1600),
        (36, 12, 4, 1550), (64, 10, 4, 1550), (100, 8, 4, 1600), (144, 6, 4, 1600),
        (196, 14, 4, 1650),
    ]
    for i, (fc, b, c, elo) in enumerate(lr_cases, 1):
        q_lr = sp.simplify(sp.sqrt(sp.Rational(fc, c)))
        p_lr = sp.simplify(b + 2 * sp.sqrt(fc * c))
        prompt = (
            f"Each identical firm in a constant-cost perfectly competitive industry has total cost $TC(Q) = {fc} + {b}Q + {c}Q^2$ "
            f"(so $MC = {b} + {2 * c}Q$). Find the long-run equilibrium market price (in dollars)."
        )
        expl = (
            f"In long-run competitive equilibrium, $P = MC = \\min ATC$, where $Q_{{LR}} = \\sqrt{{FC/c}} = {sp.latex(q_lr)}$. "
            f"Evaluating $MC({sp.latex(q_lr)}) = {b} + {2 * c}({sp.latex(q_lr)}) = {sp.latex(p_lr)}$."
        )
        qs.append(mcq(f"micro-u3-lr-price-{i:02d}", 3, "long-run-equilibrium", elo, prompt, fmt_val(p_lr),
                      [fmt_val(b), fmt_val(q_lr), fmt_val(p_lr + b)], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 4: Imperfect Competition (50 questions)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []

    # 4A. Monopoly profit-maximizing price, quantity & DWL (35: 28 mcq, 7 frq)
    # Demand P = a - b*Q -> MR = a - 2*b*Q; constant MC = c -> Q_m = (a-c)/(2b), P_m = (a+c)/2, Q_c = (a-c)/b
    # DWL = 1/2 * (P_m - c) * (Q_c - Q_m) = (a - c)^2 / (8b)
    monop_cases = [
        (100, 2, 20, 1400, False), (120, 3, 30, 1450, False), (80, 1, 20, 1400, False),
        (140, 2, 20, 1450, False), (90, 3, 30, 1450, False), (160, 4, 40, 1500, False),
        (110, 2, 30, 1450, False), (150, 3, 30, 1500, False), (100, 4, 20, 1500, False),
        (180, 3, 60, 1500, False), (70, 1, 10, 1400, False), (130, 2, 10, 1450, False),
        (200, 4, 40, 1500, False), (95, 2, 15, 1500, False), (125, 2, 25, 1500, False),
        (170, 3, 50, 1550, False), (115, 2, 35, 1500, False), (145, 3, 25, 1550, False),
        (190, 4, 30, 1550, False), (220, 5, 20, 1550, False), (85, 1, 25, 1450, False),
        (135, 3, 15, 1500, False), (155, 2, 35, 1550, False), (175, 4, 15, 1600, False),
        (210, 3, 30, 1550, False), (240, 6, 60, 1600, False), (105, 2, 25, 1500, False),
        (165, 3, 45, 1600, False),
        (100, 1, 20, 1450, True), (120, 2, 40, 1450, True), (140, 3, 20, 1500, True),
        (160, 2, 40, 1500, True), (80, 2, 20, 1450, True), (180, 4, 20, 1550, True), (200, 5, 40, 1550, True),
    ]
    for i, (a, b, mc, elo, is_frq) in enumerate(monop_cases, 1):
        qm = sp.Rational(a - mc, 2 * b)
        pm = sp.Rational(a + mc, 2)
        qc = sp.Rational(a - mc, b)
        dwl = sp.simplify(sp.Rational(1, 2) * (pm - mc) * (qc - qm))
        if i % 2 == 1:
            ans = pm
            ask = "profit-maximizing price (in dollars)"
            expl = (
                f"Set $MR = MC$ (${a} - {2 * b}Q = {mc}$) to get $Q_m = {sp.latex(qm)}$, then read price off the demand curve $P_m = {a} - {b}Q_m$. "
                f"This gives $P_m = {sp.latex(pm)}$."
            )
            dists = [fmt_val(mc), fmt_val(qm), fmt_val(a - mc)]
        else:
            ans = dwl
            ask = "deadweight loss compared to allocative efficiency (in dollars)"
            expl = (
                f"Monopoly produces $Q_m = {sp.latex(qm)}$ at $P_m = {sp.latex(pm)}$ instead of $Q_c = {sp.latex(qc)}$ at $P = MC = {mc}$. "
                f"Thus $DWL = \\frac{{1}}{{2}}(P_m - MC)(Q_c - Q_m) = {sp.latex(dwl)}$."
            )
            dists = [fmt_val(dwl * 2), fmt_val((pm - mc) * qm), fmt_val(dwl / 2)]
        prompt = (
            f"A single-price monopolist faces inverse demand $P = {a} - {b}Q$ (so $MR = {a} - {2 * b}Q$) "
            f"and constant marginal cost $MC = {mc}$. Find the monopolist's {ask}."
        )
        sk = f"micro-u4-monop-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 4, "monopoly", elo, prompt + " Enter the exact numeric value (no dollar sign).", ans, expl))
        else:
            qs.append(mcq(sk, 4, "monopoly", elo, prompt, fmt_val(ans), dists, expl))

    # 4B. Game Theory: Nash Equilibrium / Dominant Strategy (15: hard AP classics!)
    games = [
        (10, 10, 4, 15, 15, 4, 6, 6, "Both firms choose Low Price", 1450),
        (8, 8, 2, 12, 12, 2, 5, 5, "Both firms choose Advertise", 1450),
        (20, 20, 8, 28, 28, 8, 12, 12, "Both firms choose Cheat", 1500),
        (15, 15, 5, 22, 22, 5, 9, 9, "Both firms choose Discount", 1500),
        (12, 12, 3, 18, 18, 3, 7, 7, "Both firms choose Expand", 1450),
        (30, 30, 10, 40, 40, 10, 18, 18, "Both firms choose High Output", 1500),
        (14, 14, 6, 19, 19, 6, 9, 9, "Both firms choose Cut Price", 1500),
        (25, 25, 10, 35, 35, 10, 15, 15, "Both firms choose Defect", 1550),
        (16, 16, 4, 24, 24, 4, 10, 10, "Both firms choose Overproduce", 1500),
        (18, 18, 7, 26, 26, 7, 11, 11, "Both firms choose Undercut", 1550),
        (22, 22, 9, 30, 30, 9, 14, 14, "Both firms choose Promote", 1550),
        (40, 40, 15, 55, 55, 15, 25, 25, "Both firms choose Lower Fare", 1550),
        (50, 50, 20, 65, 65, 20, 30, 30, "Both firms choose Rebate", 1600),
        (28, 28, 11, 36, 36, 11, 16, 16, "Both firms choose Aggressive Bid", 1600),
        (35, 35, 12, 48, 48, 12, 20, 20, "Both firms choose Flash Sale", 1600),
    ]
    for i, (a1, a2, b1, b2, c1, c2, d1, d2, nash, elo) in enumerate(games, 1):
        strat2 = nash.replace("Both firms choose ", "")
        prompt = (
            f"Two duopolists (Firm A, Firm B) play a simultaneous game. Payoffs (A, B) are: "
            f"(Cooperate, Cooperate) = ({a1}, {a2}); (Cooperate, {strat2}) = ({b1}, {b2}); "
            f"({strat2}, Cooperate) = ({c1}, {c2}); ({strat2}, {strat2}) = ({d1}, {d2}). "
            f"What is the unique Nash equilibrium?"
        )
        expl = (
            f"Check best responses for each player: regardless of the rival's move, {strat2} yields a strictly higher payoff ({c1} > {a1} and {d1} > {b1}). "
            f"Because {strat2} is a dominant strategy for both firms, the unique Nash equilibrium is ({strat2}, {strat2})."
        )
        qs.append(mcq(f"micro-u4-game-{i:02d}", 4, "game-theory", elo, prompt, nash,
                      ["Both firms choose Cooperate", f"Firm A chooses Cooperate, Firm B chooses {strat2}", "There is no pure-strategy Nash equilibrium"], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 5: Factor Markets (50 questions)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []

    # 5A. MRP_L = MP_L * P & hiring rule (25: 20 mcq, 5 frq)
    mrp_cases = [
        (12, 5, 1300, False), (15, 4, 1350, False), (8, 9, 1350, False), (14, 6, 1350, False),
        (11, 7, 1400, False), (16, 5, 1350, False), (9, 12, 1400, False), (18, 4, 1400, False),
        (13, 8, 1400, False), (20, 6, 1400, False), (7, 15, 1450, False), (17, 5, 1450, False),
        (19, 6, 1450, False), (22, 4, 1450, False), (25, 3, 1450, False), (14, 9, 1450, False),
        (16, 7, 1450, False), (21, 5, 1500, False), (24, 4, 1500, False), (23, 6, 1500, False),
        (10, 8, 1350, True), (15, 6, 1400, True), (12, 9, 1400, True), (18, 5, 1450, True), (16, 8, 1450, True),
    ]
    for i, (mp, p, elo, is_frq) in enumerate(mrp_cases, 1):
        mrp = sp.Integer(mp * p)
        prompt = (
            f"A firm sells output in a perfectly competitive market at $P = {p}$ per unit. "
            f"Hiring the 5th worker increases output by $MP_L = {mp}$ units. "
            f"What is the maximum wage (in dollars) the firm is willing to pay the 5th worker?"
        )
        expl = (
            f"A profit-maximizing firm hires up to $MRP_L = W$, where $MRP_L = MP_L \\times P$. "
            f"Multiplying ${mp} \\times {p}$ gives a maximum wage of ${mrp}$."
        )
        sk = f"micro-u5-mrp-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 5, "factor-markets", elo, prompt + " Enter the exact numeric value (no dollar sign).", mrp, expl))
        else:
            qs.append(mcq(sk, 5, "factor-markets", elo, prompt, fmt_val(mrp),
                          [fmt_val(mp), fmt_val(p), fmt_val(mp + p)], expl))

    # 5B. Least-cost input combination: MP_L / W = MP_K / R (25: hard!)
    lc_cases = [
        (40, 10, 15, 1400), (60, 12, 18, 1400), (50, 10, 14, 1450), (36, 9, 12, 1400),
        (48, 8, 15, 1450), (72, 12, 10, 1450), (45, 15, 20, 1450), (80, 16, 12, 1450),
        (64, 8, 11, 1500), (90, 15, 14, 1500), (54, 9, 13, 1500), (70, 14, 16, 1500),
        (84, 12, 9, 1500), (96, 16, 15, 1500), (56, 7, 10, 1500), (63, 9, 12, 1500),
        (75, 15, 18, 1500), (88, 11, 14, 1550), (100, 20, 17, 1550), (108, 12, 11, 1550),
        (120, 15, 13, 1550), (66, 11, 16, 1550), (78, 13, 15, 1550), (92, 4, 7, 1600),
        (105, 15, 19, 1600),
    ]
    for i, (mpl, w, r_rent, elo) in enumerate(lc_cases, 1):
        mpk = sp.Rational(mpl * r_rent, w)
        prompt = (
            f"A firm employs labor ($W = {w}$) and capital ($R = {r_rent}$) at the least-cost combination. "
            f"If the marginal product of labor is $MP_L = {mpl}$, what must the marginal product of capital $MP_K$ equal?"
        )
        expl = (
            f"Cost minimization requires equal marginal product per dollar: $\\frac{{MP_L}}{{W}} = \\frac{{MP_K}}{{R}}$. "
            f"Solving $\\frac{{{mpl}}}{{{w}}} = \\frac{{MP_K}}{{{r_rent}}}$ yields $MP_K = {sp.latex(mpk)}$."
        )
        qs.append(mcq(f"micro-u5-leastcost-{i:02d}", 5, "least-cost-combination", elo, prompt, fmt_val(mpk),
                      [fmt_val(mpl), fmt_val(sp.Rational(mpl * w, r_rent)), fmt_val(sp.Rational(mpl, w))], expl))

    return qs


# ---------------------------------------------------------------------------
# Unit 6: Market Failure and the Role of Government (50 questions)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []

    # 6A. Negative externality DWL & Pigouvian tax (25: 20 mcq, 5 frq)
    # Demand P = a - bQ, MPC = c + dQ, constant MEC = e -> Q_m = (a-c)/(b+d), Q_opt = (a-c-e)/(b+d)
    # DWL = 1/2 * e * (Q_m - Q_opt)
    ext_cases = [
        (100, 2, 20, 2, 16, 1450, False), (90, 1, 10, 3, 12, 1450, False), (120, 3, 30, 3, 18, 1500, False),
        (110, 2, 10, 3, 20, 1500, False), (140, 4, 20, 2, 24, 1500, False), (80, 1, 20, 1, 10, 1450, False),
        (150, 3, 30, 2, 25, 1550, False), (130, 2, 10, 2, 16, 1500, False), (160, 4, 40, 4, 32, 1550, False),
        (100, 1, 20, 3, 20, 1500, False), (125, 2, 25, 3, 15, 1500, False), (170, 5, 10, 3, 24, 1550, False),
        (95, 2, 15, 2, 12, 1500, False), (145, 3, 25, 3, 30, 1550, False), (180, 4, 20, 4, 16, 1550, False),
        (200, 5, 40, 5, 40, 1600, False), (85, 1, 5, 3, 16, 1500, False), (135, 3, 15, 3, 24, 1550, False),
        (155, 2, 35, 2, 20, 1550, False), (190, 4, 30, 4, 32, 1600, False),
        (100, 2, 20, 2, 20, 1500, True), (120, 2, 20, 3, 25, 1500, True), (140, 3, 20, 3, 18, 1550, True),
        (90, 1, 10, 1, 12, 1450, True), (160, 4, 40, 4, 24, 1550, True),
    ]
    for i, (a, b, c, d, mec, elo, is_frq) in enumerate(ext_cases, 1):
        q_m = sp.Rational(a - c, b + d)
        q_opt = sp.Rational(a - c - mec, b + d)
        dwl = sp.simplify(sp.Rational(1, 2) * mec * (q_m - q_opt))
        prompt = (
            f"A market has inverse demand (MSB = MPB) $P = {a} - {b}Q$ and private marginal cost $MPC = {c} + {d}Q$. "
            f"Production generates a constant negative externality of $MEC = {mec}$ per unit. "
            f"Find the deadweight loss (in dollars) of the unregulated market outcome."
        )
        expl = (
            f"The unregulated market overproduces at $Q_m = {sp.latex(q_m)}$ instead of the socially optimal $Q_{{opt}} = {sp.latex(q_opt)}$ where $MSB = MSC$. "
            f"Deadweight loss is $DWL = \\frac{{1}}{{2}}(MEC)(Q_m - Q_{{opt}}) = {sp.latex(dwl)}$."
        )
        sk = f"micro-u6-ext-dwl-{i:02d}"
        if is_frq:
            qs.append(frq(sk, 6, "externalities", elo, prompt + " Enter the exact numeric value (no dollar sign).", dwl, expl))
        else:
            qs.append(mcq(sk, 6, "externalities", elo, prompt, fmt_val(dwl),
                          [fmt_val(dwl * 2), fmt_val(mec * q_m), fmt_val(q_m - q_opt)], expl))

    # 6B. Public goods, Externality remedies, and Tax incidence (25: hard conceptual)
    concepts = [
        ("neg-tax", 1400, "A steel plant emits sulfur dioxide, creating a constant marginal external cost of 15 dollars per ton. Which policy restores allocative efficiency?",
         "A Pigouvian per-unit tax of 15 dollars per ton", ["A per-unit subsidy of 15 dollars per ton", "A price ceiling below equilibrium", "A lump-sum tax of 15 dollars"]),
        ("pos-sub", 1400, "Vaccinations generate a marginal external benefit of 25 dollars per dose. Without intervention, how does the market outcome compare to the social optimum?",
         "The market underproduces because MPB < MSB; a 25 dollars per-unit subsidy restores efficiency",
         ["The market overproduces because MSC > MPC", "The market is allocatively efficient", "A 25 dollars per-unit tax restores efficiency"]),
        ("pub-good", 1350, "National defense and lighthouses are classic examples of pure public goods. Which two characteristics define a pure public good?",
         "Non-rival in consumption and non-excludable", ["Rival in consumption and excludable", "Rival in consumption and non-excludable", "Non-rival in consumption and excludable"]),
        ("free-rider", 1400, "Why do private markets typically underprovide pure public goods?",
         "Non-excludability creates a free-rider problem, preventing firms from capturing full marginal social benefit",
         ["Marginal cost of serving an extra user is infinite", "Public goods always generate negative externalities", "Consumers have zero willingness to pay"]),
        ("tragedy", 1450, "An unregulated ocean fishery is overharvested each season. Which classification explains this market failure?",
         "Common-pool resource: rival in consumption but non-excludable", ["Pure public good: non-rival and non-excludable", "Club good: non-rival and excludable", "Private good: rival and excludable"]),
        ("coase", 1500, "According to the Coase Theorem, when can private bargaining resolve an externality without government taxes or subsidies?",
         "When property rights are clearly defined and transaction costs are negligible",
         ["Only when the government owns both firms", "Whenever there are millions of affected parties", "Only when marginal external cost equals zero"]),
        ("lorenz", 1450, "If a country's Lorenz curve bows farther away from the 45-degree line of equality, what happens to its Gini coefficient?",
         "The Gini coefficient increases toward 1, indicating greater income inequality",
         ["The Gini coefficient decreases toward 0", "The Gini coefficient becomes negative", "Income distribution becomes perfectly equal"]),
        ("regressive", 1400, "A state raises revenue through a flat 8% sales tax on groceries. Why do economists classify this tax as regressive?",
         "Lower-income households spend a larger share of their income on taxed goods, paying a higher average tax rate",
         ["Higher-income households pay fewer total dollars in sales tax", "The statutory tax rate falls as purchases rise", "It only applies to corporate profits"]),
        ("nat-monop-reg", 1500, "If regulators force a natural monopoly to charge the socially optimal price (P = MC) where MC < ATC, what occurs?",
         "The firm incurs an economic loss and requires a lump-sum government subsidy to stay in business",
         ["The firm earns positive economic profit", "Deadweight loss doubles", "Average total cost falls to zero"]),
        ("fair-return", 1500, "Under fair-return pricing (P = ATC) for a natural monopoly, what is the firm's economic profit?",
         "Zero economic profit (normal profit), though some deadweight loss remains because P > MC",
         ["Positive economic profit with zero deadweight loss", "Negative economic profit requiring a subsidy", "Allocative efficiency with P = MC"]),
    ]
    # Expand 10 core concepts + 15 distinct quantitative Gini/tax/subsidy items = 25
    for i, (slug, elo, prompt, ans, dists) in enumerate(concepts, 1):
        expl = f"Core economic principle: {ans}."
        qs.append(mcq(f"micro-u6-concept-{i:02d}", 6, "market-failure", elo, prompt, ans, dists, expl))

    # 15 quantitative average vs marginal tax rate items
    tax_brackets = [
        (50000, 10000, 20000, 20, 1400), (60000, 12000, 30000, 25, 1450),
        (40000, 6000, 20000, 20, 1400), (80000, 16000, 20000, 30, 1450),
        (100000, 22000, 25000, 32, 1500), (50000, 8000, 10000, 24, 1450),
        (70000, 14000, 30000, 28, 1500), (90000, 18000, 10000, 35, 1500),
        (45000, 9000, 15000, 22, 1450), (55000, 11000, 25000, 26, 1500),
        (65000, 13000, 15000, 30, 1500), (75000, 15000, 25000, 32, 1500),
        (85000, 17000, 15000, 34, 1550), (120000, 30000, 30000, 36, 1550),
        (150000, 36000, 50000, 40, 1600),
    ]
    for i, (inc1, tax1, d_inc, m_rate, elo) in enumerate(tax_brackets, 1):
        new_tax = tax1 + sp.Rational(m_rate, 100) * d_inc
        new_inc = inc1 + d_inc
        avg_rate = sp.simplify(100 * new_tax / new_inc)
        prompt = (
            f"A taxpayer earning ${inc1}$ pays ${tax1}$ in income tax. "
            f"If their income rises by ${d_inc}$ and the marginal tax rate on the extra income is ${m_rate}\\%$, "
            f"what is their new average tax rate (in percent)?"
        )
        expl = (
            f"New total tax is ${tax1} + {m_rate}\\%({d_inc}) = {sp.latex(new_tax)}$ on income ${new_inc}$. "
            f"Dividing gives an average tax rate of ${sp.latex(avg_rate)}\\%$."
        )
        qs.append(mcq(f"micro-u6-taxrate-{i:02d}", 6, "tax-structures", elo, prompt, fmt_val(avg_rate),
                      [fmt_val(m_rate), fmt_val(sp.Rational(100 * tax1, inc1)), fmt_val(avg_rate + 2)], expl))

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
    validate_batch(questions, expected_count=300, expected_units=6, min_hard=280)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 SymPy-verified, CED-aligned AP Microeconomics questions across all 6 units.",
        questions,
    )


if __name__ == "__main__":
    main()
