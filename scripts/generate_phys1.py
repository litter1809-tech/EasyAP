"""Generate 300 verified AP Physics 1 questions across all 7 DB units (mostly hard)."""

from __future__ import annotations

import math
from pathlib import Path

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-physics-1"
OUT = Path(__file__).resolve().parents[1] / "supabase" / "migrations" / "20261213184500_seed_ap_physics_1_300.sql"


def q(
    sk: str,
    u: int,
    topic: str,
    elo: int,
    prompt: str,
    ans: str,
    dists: list[str],
    expl: str,
) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


def tri_pack(unit: int, prefix: str, items: list[tuple]) -> list[dict]:
    """Expand (slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2) into 3 AP-style MCQs."""
    qs: list[dict] = []
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in items:
        qs.append(q(f"{prefix}-{slug}-app", unit, topic, elo,
                    f"{scen}\n\nWhich AP Physics 1 principle BEST explains this?",
                    cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"{prefix}-{slug}-mech", unit, topic, min(1650, elo + 50),
                    f"What is the core physical meaning of **{cname}**?",
                    f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It violates conservation of energy"],
                    f"{cname} {mech}."))
        qs.append(q(f"{prefix}-{slug}-diff", unit, topic, min(1650, elo + 100),
                    f"How does **{contrast}** differ from **{cname}**?",
                    f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} are synonyms", f"{contrast} is a type of {d2}"],
                    f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


# ---------------------------------------------------------------------------
# Unit 1: Kinematics (43)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []
    # 1A. Constant acceleration displacement x = v0 t + 1/2 a t^2 (10)
    kin_cases = [
        (0, 4, 5, 1350), (6, 2, 4, 1400), (10, -2, 3, 1400), (0, 6, 4, 1400),
        (5, 4, 6, 1450), (12, -4, 2, 1450), (8, 3, 4, 1500), (20, -5, 4, 1500),
        (4, 2, 8, 1550), (15, -3, 4, 1550),
    ]
    for i, (v0, a, t, elo) in enumerate(kin_cases, 1):
        dx = v0 * t + 0.5 * a * (t ** 2)
        ans = f"{dx:g} m"
        cands = [
            f"{v0 * t + a * (t ** 2):g} m",
            f"{v0 * t:g} m",
            f"{dx + a * t:g} m",
            f"{abs(dx - 10):g} m",
            f"{dx * 2:g} m",
        ]
        dists = []
        for c in cands:
            if c != ans and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        prompt = f"An object starts with velocity $v_0 = {v0}$ m/s and undergoes constant acceleration $a = {a}\\text{{ m/s}}^2$ for $t = {t}$ s. What is its displacement $\\Delta x$?"
        expl = f"Using $\\Delta x = v_0 t + \\frac{{1}}{{2}} a t^2 = ({v0})({t}) + 0.5({a})({t}^2) = {dx:g}$ m."
        qs.append(q(f"p1-u1-disp-{i:02d}", 1, "kinematics-1d", elo, prompt, ans, dists, expl))

    # 1B. Horizontal projectile range R = v0 * sqrt(2h/g) with g = 10 m/s^2 (6)
    proj_cases = [
        (10, 20, 1450), (15, 20, 1450), (12, 45, 1500), (8, 80, 1500), (20, 5, 1550), (6, 45, 1600),
    ]
    for i, (v0, h, elo) in enumerate(proj_cases, 1):
        t_fall = math.sqrt(2 * h / 10.0)
        rng = v0 * t_fall
        prompt = f"A ball rolls horizontally off a {h} m high cliff at $v_0 = {v0}$ m/s (use $g = 10\\text{{ m/s}}^2$, ignore air resistance). How far horizontally from the base of the cliff does it land?"
        expl = f"Fall time is $t = \\sqrt{{2h/g}} = \\sqrt{{{2 * h}/10}} = {t_fall:g}$ s, so horizontal range is $R = v_0 t = ({v0})({t_fall:g}) = {rng:g}$ m."
        qs.append(q(f"p1-u1-proj-{i:02d}", 1, "projectile-motion", elo, prompt, f"{rng:g} m",
                    [f"{rng * 2:g} m", f"{rng / 2:g} m", f"{rng * 1.5:g} m"], expl))

    # 1C. 9 core Unit 1 concepts x 3 = 27 (10 + 6 + 27 = 43)
    items = [
        ("vt-area", "graphs", 1400, "Area under a velocity-time graph",
         "A cart's $v(t)$ graph forms a trapezoid above the time axis from $t = 0$ to $t = 6$ s.",
         "equals the object's net displacement $\\Delta x$ during that time interval",
         "Slope of a velocity-time graph", "equals the object's instantaneous acceleration $a$",
         "Average speed", "Impulse"),
        ("xt-slope", "graphs", 1350, "Slope of a position-time graph",
         "A runner's $x(t)$ curve becomes steeper and upward-curving over time.",
         "equals instantaneous velocity, with increasing slope indicating positive acceleration",
         "Area under a position-time graph", "has no standard physical meaning in AP Physics 1 kinematics",
         "Net force", "Work"),
        ("free-fall", "kinematics-1d", 1450, "Acceleration at the apex of vertical free fall",
         "A ball thrown straight upward momentarily stops at its highest point ($v = 0$ m/s).",
         "remains constant at $g = 9.8\\text{ m/s}^2$ downward even at the instant velocity is zero",
         "Zero acceleration", "occurs only when net force is zero and velocity stays constant",
         "Terminal velocity", "Centripetal acceleration"),
        ("proj-indep", "projectile-motion", 1450, "Independence of horizontal and vertical projectile motion",
         "Bullet A is dropped from rest at the exact instant Bullet B is fired horizontally from the same height over flat ground.",
         "ensures both projectiles hit the ground at the exact same time because vertical motion depends only on height and $g$",
         "Coupled air drag", "causes horizontal speed to reduce vertical acceleration in viscous media",
         "Circular motion", "Harmonic oscillation"),
        ("proj-apex", "projectile-motion", 1450, "Velocity at the peak of an angled projectile",
         "A soccer ball kicked at 40 degrees above horizontal reaches its maximum height.",
         "is purely horizontal ($v_x = v_0 \\cos\\theta \\ne 0$) while vertical velocity $v_y = 0$",
         "Zero total speed", "occurs only for a projectile launched strictly straight up at 90 degrees",
         "Maximum potential energy only", "Infinite acceleration"),
        ("rel-vel", "relative-motion", 1500, "Relative velocity vector addition",
         "A boat steers straight across a river at 4 m/s while the current flows downstream at 3 m/s, giving a resultant ground speed of 5 m/s.",
         "combines perpendicular velocity components via vector addition while crossing time depends only on the cross-river component",
         "Scalar speed addition", "adds magnitudes directly without accounting for direction",
         "Centripetal acceleration", "Impulse"),
        ("slow-down", "kinematics-1d", 1450, "Opposite signs of velocity and acceleration",
         "A car moving in the negative direction ($v = -15$ m/s) has positive acceleration ($a = +3\\text{{ m/s}}^2$).",
         "causes the object to slow down (speed decreases) whenever velocity and acceleration point in opposite directions",
         "Negative acceleration", "causes an object to speed up if its velocity is also negative",
         "Zero displacement", "Constant speed"),
        ("avg-vel", "kinematics-1d", 1400, "Average velocity vs average speed",
         "A swimmer completes one full 50 m lap down and 50 m back to the starting wall in 50 s.",
         "equals total displacement divided by time (0 m/s for a round trip), unlike average speed (total distance / time = 2 m/s)",
         "Instantaneous velocity", "gives speed and direction at a single instant",
         "Average acceleration", "Momentum"),
        ("at-area", "graphs", 1500, "Area under an acceleration-time graph",
         "A rocket's $a(t)$ graph is a positive rectangle of height $4\\text{{ m/s}}^2$ lasting 5 s.",
         "equals the change in velocity $\\Delta v$ (not the final velocity unless $v_0 = 0$)",
         "Slope of an acceleration-time graph", "equals jerk (rate of change of acceleration)",
         "Net displacement", "Kinetic energy"),
    ]
    qs.extend(tri_pack(1, "p1-u1", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Dynamics (43)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    # 2A. Newton's 2nd Law, Atwood, friction, incline calculations (16)
    fnet_cases = [
        (4, 20, 4, 1400), (5, 35, 10, 1400), (2, 18, 6, 1450), (8, 40, 8, 1450),
        (10, 50, 20, 1500), (6, 30, 12, 1500),
    ]
    for i, (m, f_app, f_fric, elo) in enumerate(fnet_cases, 1):
        a = (f_app - f_fric) / m
        prompt = f"A {m} kg crate is pushed across a rough floor with a horizontal force of {f_app} N while kinetic friction opposes with {f_fric} N. What is the crate's acceleration?"
        expl = f"By Newton's 2nd Law, $a = F_{{\\text{{net}}}} / m = ({f_app} - {f_fric}) / {m} = {a:g}\\text{{ m/s}}^2$."
        qs.append(q(f"p1-u2-fnet-{i:02d}", 2, "newtons-second-law", elo, prompt, f"{a:g} m/s^2".replace("^2", " squared"),
                    [f"{f_app / m:g} m/s squared", f"{(f_app + f_fric) / m:g} m/s squared", f"{f_fric / m:g} m/s squared"], expl))

    # Atwood machine a = (m2 - m1) g / (m1 + m2) with g = 10 (5)
    atwood = [
        (2, 3, 1500), (1, 3, 1500), (3, 7, 1550), (4, 6, 1550), (2, 8, 1600),
    ]
    for i, (m1, m2, elo) in enumerate(atwood, 1):
        a = (m2 - m1) * 10.0 / (m1 + m2)
        prompt = f"Two blocks ($m_1 = {m1}$ kg and $m_2 = {m2}$ kg) hang over an ideal frictionless, massless pulley (Atwood machine, $g = 10\\text{{ m/s}}^2$). What is the magnitude of their acceleration?"
        expl = f"System acceleration is $a = (m_2 - m_1)g / (m_1 + m_2) = ({m2} - {m1})(10) / ({m1} + {m2}) = {a:g}\\text{{ m/s}}^2$."
        qs.append(q(f"p1-u2-atw-{i:02d}", 2, "systems-of-objects", elo, prompt, f"{a:g} m/s squared",
                    [f"{10.0:g} m/s squared", f"{(m2 - m1) * 10.0 / m2:g} m/s squared", f"{(m2 - m1) * 10.0 / m1:g} m/s squared"], expl))

    # Elevator apparent weight N = m(g + a) (5)
    elev = [
        (60, 2, "upward", 1450), (60, -2, "downward", 1500), (50, 4, "upward", 1500),
        (80, -2.5, "downward", 1550), (70, 0, "constant velocity upward", 1450),
    ]
    for i, (m, a, desc, elo) in enumerate(elev, 1):
        n_val = m * (10.0 + a)
        prompt = f"A {m} kg person stands on a scale in an elevator accelerating {desc} at $|a| = {abs(a):g}\\text{{ m/s}}^2$ ($g = 10\\text{{ m/s}}^2$). What normal force does the scale read?"
        expl = f"From $N - mg = ma$, $N = m(g + a) = {m}(10 + {a:g}) = {n_val:g}$ N."
        cands = [f"{m * (10.0 - a):g} N", f"{m * 10.0:g} N", f"{m * abs(a):g} N", f"{n_val + 100:g} N", f"{n_val - 100:g} N"]
        dists = []
        for c in cands:
            if c != f"{n_val:g} N" and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        qs.append(q(f"p1-u2-elev-{i:02d}", 2, "normal-force", elo, prompt, f"{n_val:g} N", dists, expl))

    # 2B. 9 core Unit 2 concepts x 3 = 27 (16 + 27 = 43)
    items = [
        ("n3-pair", "newtons-third-law", 1450, "Newton's Third Law action-reaction pair",
         "A heavy truck collides head-on with a small mosquito; both exert forces on each other during impact.",
         "acts on two DIFFERENT objects with equal magnitude and opposite direction, regardless of their masses",
         "Balanced forces on one object", "act on the same object and cancel to produce zero acceleration",
         "Inertia", "Centripetal force"),
        ("static-fric", "friction", 1450, "Static friction adjusting up to $\\mu_s N$",
         "A 100 N crate sits at rest on a floor with $\\mu_s = 0.5$ ($f_{s,\\max} = 50$ N) while a person pushes horizontally with 20 N.",
         "matches the applied force (20 N) to prevent slipping and only reaches $\\mu_s N$ right before motion begins",
         "Kinetic friction", "maintains a roughly constant magnitude $\\mu_k N$ opposing sliding motion",
         "Normal force", "Tension"),
        ("incline-n", "inclined-plane", 1450, "Normal force on a frictionless incline",
         "A block slides down a ramp tilted at angle $\\theta$ above the horizontal.",
         "equals $mg \\cos\\theta$ (less than $mg$) while the component of gravity parallel to the ramp is $mg \\sin\\theta$",
         "Horizontal normal force", "equals $mg$ when no vertical applied forces act on a flat surface",
         "Centripetal force", "Buoyant force"),
        ("inertia", "newtons-first-law", 1350, "Newton's First Law (inertia)",
         "A passenger lurches forward relative to a car when the driver slams on the brakes.",
         "describes an object's tendency to maintain constant velocity unless acted on by a nonzero net external force",
         "Net accelerating force", "changes an object's velocity at rate $a = F_{\\text{net}} / m$",
         "Static friction", "Torque"),
        ("mass-weight", "forces", 1400, "Inertial mass vs gravitational weight",
         "An astronaut takes a 10 kg toolbox from Earth to the Moon, where $g$ is one-sixth as strong.",
         "keeps mass (10 kg) constant everywhere while weight ($W = mg$) decreases proportionally with local gravitational field $g$",
         "Normal force", "is a contact support force that varies with acceleration and surface angle",
         "Kinetic friction", "Impulse"),
        ("two-block", "systems-of-objects", 1550, "Internal vs external forces in a two-block system",
         "Block A pushes Block B across a frictionless table under an external force $F$; both accelerate together at $a = F / (m_A + m_B)$.",
         "cancels internal action-reaction contact forces when finding system acceleration, then isolates one block to find the internal contact force",
         "Single-object free-body diagram", "includes all forces exerted ON that individual object, including internal contact forces",
         "Static equilibrium", "Air drag"),
        ("pull-angle", "friction", 1550, "Pulling a sled upward at an angle reduces normal force",
         "Pulling a heavy sled with a rope angled 30 degrees above horizontal makes it easier to slide than pushing downward at 30 degrees.",
         "reduces normal force ($N = mg - F \\sin\\theta$), which lowers kinetic friction $f_k = \\mu_k N$",
         "Pushing downward at an angle", "increases normal force ($N = mg + F \\sin\\theta$) and increases friction",
         "Increasing mass", "Zero friction"),
        ("hooke-spring", "springs", 1450, "Hooke's Law restoring force ($F_s = -kx$)",
         "A spring with stiffness $k = 200$ N/m stretches 0.15 m when a 30 N weight hangs at rest from it.",
         "exerts a linear restoring force proportional to displacement from equilibrium in the opposite direction",
         "Constant gravity", "exerts the same downward force $mg$ regardless of spring stretch",
         "Kinetic friction", "Air resistance"),
        ("term-vel", "forces", 1500, "Terminal velocity with air drag",
         "A skydiver falls until upward air resistance equals downward weight $mg$, then descends at constant speed.",
         "occurs when velocity-dependent drag balances gravity so net force and acceleration drop to zero",
         "Free fall in vacuum", "accelerates continuously at constant $g$ with no upper speed limit",
         "Static friction", "Centripetal force"),
    ]
    qs.extend(tri_pack(2, "p1-u2", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Circular Motion and Gravitation (43)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []
    # 3A. Centripetal acceleration, Fc, and Universal Gravitation scaling (16)
    ac_cases = [
        (6, 3, 2, 1400), (10, 5, 4, 1400), (12, 6, 3, 1450), (8, 4, 5, 1450),
        (20, 10, 2, 1500), (15, 5, 4, 1500),
    ]
    for i, (v, r, m, elo) in enumerate(ac_cases, 1):
        fc = m * (v ** 2) / r
        prompt = f"A {m} kg object moves in a horizontal circle of radius $r = {r}$ m at constant speed $v = {v}$ m/s. What is the magnitude of the net centripetal force?"
        expl = f"Centripetal force is $F_c = mv^2 / r = ({m})({v}^2) / {r} = {fc:g}$ N."
        qs.append(q(f"p1-u3-fc-{i:02d}", 3, "circular-motion", elo, prompt, f"{fc:g} N",
                    [f"{m * v / r:g} N", f"{(v ** 2) / r:g} N", f"{fc * 2:g} N"], expl))

    # Universal gravitation inverse-square & mass scaling (10)
    grav_cases = [
        ("distance is doubled", "F/4", ["F/2", "2F", "4F"], 1400, "By $F = G m_1 m_2 / r^2$, doubling $r$ divides $F$ by $2^2 = 4$."),
        ("distance is tripled", "F/9", ["F/3", "3F", "9F"], 1450, "Tripling $r$ reduces gravitational force by $3^2 = 9$."),
        ("distance is cut in half", "4F", ["2F", "F/2", "F/4"], 1450, "Halving $r$ multiplies gravitational force by $1/(1/2)^2 = 4$."),
        ("both masses are doubled at the same distance", "4F", ["2F", "F", "8F"], 1450, "Doubling both $m_1$ and $m_2$ multiplies $F$ by $2 \\times 2 = 4$."),
        ("one mass is doubled and distance is doubled", "F/2", ["F", "F/4", "2F"], 1550, "Factor is $2 / 2^2 = 2/4 = 1/2$, giving $F/2$."),
        ("a planet has twice Earth's mass and twice Earth's radius", "g/2", ["g", "2g", "g/4"], 1550, "Surface gravity $g = GM/R^2$ scales by $2 / 2^2 = 1/2$."),
        ("a planet has four times Earth's mass and twice Earth's radius", "g", ["2g", "4g", "g/2"], 1550, "Surface gravity $g = GM/R^2$ scales by $4 / 2^2 = 1$."),
        ("a satellite orbits at radius 4R instead of R", "v/2", ["v/4", "2v", "v/16"], 1600, "Orbital speed $v = \\sqrt{GM/r}$ scales as $1/\\sqrt{4} = 1/2$."),
        ("speed in a circle of fixed radius is doubled", "4Fc", ["2Fc", "Fc/2", "Fc/4"], 1450, "Since $F_c = mv^2/r$, doubling $v$ quadruples $F_c$."),
        ("radius of a circle is doubled at constant speed", "Fc/2", ["Fc/4", "2Fc", "4Fc"], 1450, "Since $F_c = mv^2/r$, doubling $r$ halves $F_c$."),
    ]
    for i, (cond, ans, dists, elo, expl) in enumerate(grav_cases, 1):
        prompt = f"Two objects experience a force (or orbital quantity) of $F$ (or $g, v, F_c$). If {cond}, what is the new value?"
        qs.append(q(f"p1-u3-scale-{i:02d}", 3, "gravitation-scaling", elo, prompt, ans, dists, expl))

    # 3B. 9 core Unit 3 concepts x 3 = 27 (16 + 27 = 43)
    items = [
        ("centrip-dir", "circular-motion", 1400, "Direction of centripetal acceleration and net force",
         "A car rounds a flat circular track at a constant speed of 20 m/s.",
         "points strictly toward the center of the circle, perpendicular to the tangential velocity vector",
         "Tangential acceleration", "points along or opposite the velocity vector to change the object's speed",
         "Centrifugal force", "Gravitational pull"),
        ("flat-curve", "circular-motion", 1500, "Static friction as centripetal force on a flat turn",
         "A car drives around an unbanked circular curve without skidding; its maximum safe speed is $v_{\\max} = \\sqrt{\\mu_s g r}$, independent of the car's mass.",
         "provides the inward centripetal force via static friction between tires and road",
         "Banked frictionless curve", "uses the horizontal component of the normal force ($N \\sin\\theta$) as the centripetal force",
         "Kinetic friction", "Engine thrust"),
        ("vert-loop", "circular-motion", 1550, "Minimum speed at the top of a vertical loop",
         "A roller coaster car barely stays on the track at the top of a vertical loop of radius $R$ when $N = 0$ and $v = \\sqrt{gR}$.",
         "uses gravity alone to supply the required downward centripetal force ($mg = mv^2 / R$) at the critical minimum speed",
         "Bottom of a vertical loop", "requires normal force $N = mg + mv^2 / R$ greater than weight to accelerate the car upward",
         "Horizontal orbit", "Free fall"),
        ("string-break", "circular-motion", 1400, "Tangential path when centripetal force vanishes",
         "A stone whirled in a horizontal circle on a string is released when the string snaps.",
         "flies off in a straight line tangent to the circle at the point of release by Newton's First Law",
         "Radial outward path", "is a common misconception that falsely assumes an outward centrifugal force",
         "Spiral inward", "Parabolic hover"),
        ("orbit-freefall", "gravitation", 1450, "Weightlessness of astronauts in orbit",
         "Astronauts aboard the International Space Station float inside the cabin even though Earth's gravity there is still ~89% of surface gravity.",
         "occurs because both the astronauts and the station are in continuous free fall around Earth with zero normal force between them",
         "Zero gravity", "would only occur infinitely far from all massive bodies",
         "Magnetic levitation", "Air buoyancy"),
        ("kepler-3", "gravitation", 1550, "Kepler's Third Law ($T^2 \\propto r^3$)",
         "A moon orbiting a planet at twice the orbital radius of an inner moon takes $\\sqrt{8} \\approx 2.83$ times as long to complete one orbit.",
         "relates orbital period squared to orbital radius cubed for satellites orbiting the same central mass",
         "Kepler's Second Law", "states that a planet sweeps out equal areas in equal times due to conservation of angular momentum",
         "Hooke's Law", "Newton's Third Law"),
        ("orbit-mass", "gravitation", 1500, "Orbital speed independence of satellite mass",
         "A 100 kg weather satellite and a 5,000 kg space telescope orbit Earth at the exact same altitude.",
         "gives both satellites the exact same orbital speed $v = \\sqrt{GM/r}$ because satellite mass cancels out",
         "Gravitational force on the satellite", "is 50 times larger on the heavier telescope ($F = GMm/r^2$)",
         "Kinetic energy", "Momentum"),
        ("conical-pend", "circular-motion", 1550, "Conical pendulum force decomposition",
         "A bob on a string swings in a horizontal circle with the string making angle $\\theta$ with the vertical.",
         "balances weight vertically ($T \\cos\\theta = mg$) while the horizontal tension component ($T \\sin\\theta = mv^2/r$) provides centripetal force",
         "Simple planar pendulum", "oscillates back and forth in a vertical arc under tangential restoring gravity",
         "Atwood machine", "Spring-mass oscillator"),
        ("g-field", "gravitation", 1450, "Gravitational field strength $g = GM/r^2$",
         "Moving from Earth's surface ($r = R_E$) to an altitude of one Earth radius ($r = 2R_E$) reduces gravitational field strength to $g/4$.",
         "depends only on the source planet's mass and distance from its center, not on the test mass placed there",
         "Gravitational potential energy", "equals $-GMm/r$ and depends on both masses",
         "Normal force", "Inertia"),
    ]
    qs.extend(tri_pack(3, "p1-u3", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Energy (43)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []
    # 4A. Work, KE, PE, spring PE, power calculations (16)
    ke_cases = [
        (2, 10, 1350), (4, 5, 1350), (6, 4, 1400), (10, 6, 1400), (8, 5, 1450), (3, 8, 1450),
    ]
    for i, (m, v, elo) in enumerate(ke_cases, 1):
        ke = 0.5 * m * (v ** 2)
        prompt = f"A {m} kg block slides at $v = {v}$ m/s. What is its kinetic energy?"
        expl = f"Kinetic energy is $K = \\frac{{1}}{{2}} m v^2 = 0.5({m})({v}^2) = {ke:g}$ J."
        qs.append(q(f"p1-u4-ke-{i:02d}", 4, "kinetic-energy", elo, prompt, f"{ke:g} J",
                    [f"{m * v:g} J", f"{m * (v ** 2):g} J", f"{ke * 1.5:g} J"], expl))

    # Spring PE = 1/2 k x^2 (5)
    sp_cases = [
        (200, 0.2, 1450), (400, 0.1, 1450), (100, 0.4, 1500), (500, 0.2, 1500), (800, 0.1, 1550),
    ]
    for i, (k, x, elo) in enumerate(sp_cases, 1):
        us = round(0.5 * k * (x ** 2), 2)
        prompt = f"A spring with constant $k = {k}$ N/m is compressed by $x = {x}$ m. How much elastic potential energy is stored in the spring?"
        expl = f"Elastic potential energy is $U_s = \\frac{{1}}{{2}} k x^2 = 0.5({k})({x}^2) = {us:g}$ J."
        qs.append(q(f"p1-u4-spe-{i:02d}", 4, "spring-energy", elo, prompt, f"{us:g} J",
                    [f"{round(k * x, 2):g} J", f"{round(k * (x ** 2), 2):g} J", f"{round(us / 2, 2):g} J"], expl))

    # Energy conservation drop v = sqrt(2gh) (5)
    drop_cases = [
        (5, 1400), (20, 1450), (45, 1500), (80, 1500), (125, 1550),
    ]
    for i, (h, elo) in enumerate(drop_cases, 1):
        v = math.sqrt(2 * 10 * h)
        prompt = f"A frictionless roller coaster starts from rest at height $h = {h}$ m ($g = 10\\text{{ m/s}}^2$). What is its speed at the bottom ($h = 0$)?"
        expl = f"From $mgh = \\frac{{1}}{{2}}mv^2$, $v = \\sqrt{{2gh}} = \\sqrt{{2(10)({h})}} = {v:g}$ m/s."
        qs.append(q(f"p1-u4-drop-{i:02d}", 4, "conservation-energy", elo, prompt, f"{v:g} m/s",
                    [f"{v / 2:g} m/s", f"{v * 2:g} m/s", f"{10 * h:g} m/s"], expl))

    # 4B. 9 core Unit 4 concepts x 3 = 27 (16 + 27 = 43)
    items = [
        ("work-perp", "work", 1450, "Zero work by a perpendicular force",
         "A satellite orbits Earth in a perfect circle at constant speed while gravity pulls strictly toward Earth's center.",
         "does zero work ($W = F d \\cos 90^\\circ = 0$) because the force is always perpendicular to displacement",
         "Positive work", "transfers energy INTO the system when force has a component along displacement",
         "Negative work", "Power"),
        ("work-ke", "work-energy", 1450, "Work-Energy Theorem ($W_{\\text{net}} = \\Delta K$)",
         "Net work of +60 J is done on a 3 kg cart initially at rest, increasing its kinetic energy to 60 J.",
         "states that the net work done by ALL forces on an object equals its change in kinetic energy",
         "Potential energy", "is defined only for conservative internal forces within a multi-object system",
         "Impulse", "Momentum"),
        ("open-closed", "systems-energy", 1500, "Open vs closed energy systems",
         "If a falling ball alone is chosen as the system, Earth's gravity is an external force doing positive work; if the ball-Earth system is chosen, gravitational potential energy converts to kinetic energy internally.",
         "determines whether gravity is modeled as external work or internal gravitational potential energy",
         "Nonconservative friction", "dissipates mechanical energy into thermal energy inside a block-floor system",
         "Elastic collision", "Static equilibrium"),
        ("path-indep", "conservation-energy", 1450, "Path independence of conservative forces",
         "Three identical blocks start from rest at height $h$ and slide down three different frictionless ramps (steep, curved, gentle); all reach the bottom with identical speed $\\sqrt{2gh}$.",
         "ensures work done by gravity depends only on vertical height change $\\Delta y$, not on the shape of the path",
         "Friction work", "is path-dependent, dissipating more thermal energy along a longer rough path",
         "Time of descent", "Average power"),
        ("fx-area", "work", 1450, "Area under a Force-Position ($F$ vs $x$) graph",
         "A variable spring force increases linearly from 0 N to 40 N over a stretch of 0.5 m, forming a triangle of area 10 J.",
         "equals the work done by that force over the displacement interval",
         "Area under a Force-Time graph", "equals the impulse $J = \\Delta p$ imparted to the object",
         "Slope of $F(x)$", "Power"),
        ("power-fv", "power", 1500, "Instantaneous mechanical power ($P = W/t = Fv$)",
         "A winch lifts a 500 N load at a constant speed of 2 m/s, delivering 1,000 W of power.",
         "measures the rate at which energy is transferred or work is done per unit time",
         "Total work", "depends only on force and displacement, regardless of how fast the lift occurs",
         "Kinetic energy", "Impulse"),
        ("stop-dist", "work-energy", 1550, "Braking distance scaling with $v^2$",
         "A car traveling at $2v$ requires FOUR times as much braking distance to stop under the same constant friction force as at speed $v$.",
         "follows from $f_k d = \\frac{1}{2}mv^2$, so stopping distance scales quadratically with initial speed",
         "Stopping time", "scales linearly with initial speed ($t = v/a$) under constant deceleration",
         "Momentum", "Power"),
        ("spring-launch", "conservation-energy", 1550, "Compressing a spring twice as far quadruples launch height",
         "A vertical spring launcher compressed by $x$ fires a ball to height $h$; compressing it by $2x$ fires the ball to height $4h$.",
         "converts $U_s = \\frac{1}{2}kx^2$ into $mgh$, so height scales with $x^2$",
         "Launch speed", "scales linearly with compression $x$ because $\\frac{1}{2}kx^2 = \\frac{1}{2}mv^2$",
         "Spring force", "Period"),
        ("mech-loss", "work-energy", 1500, "Mechanical energy dissipation by kinetic friction",
         "A block slides down a rough ramp and reaches the bottom with 30 J of kinetic energy instead of the 50 J of initial gravitational potential energy.",
         "converts the missing 20 J of mechanical energy into internal thermal energy via negative friction work",
         "Elastic bounce", "conserves total mechanical energy without thermal loss",
         "Normal force work", "Conservation of momentum"),
    ]
    qs.extend(tri_pack(4, "p1-u4", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Momentum (43)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    # 5A. Perfectly inelastic collisions & impulse-momentum calculations (16)
    inel_cases = [
        (2, 6, 4, 0, 1400), (3, 8, 1, 0, 1400), (4, 5, 6, 0, 1450), (5, 4, 5, 0, 1450),
        (2, 10, 3, 0, 1500), (4, 6, 2, -3, 1550), (3, 4, 3, -2, 1550), (2, 9, 4, -3, 1600),
    ]
    for i, (m1, v1, m2, v2, elo) in enumerate(inel_cases, 1):
        vf = (m1 * v1 + m2 * v2) / (m1 + m2)
        prompt = f"A {m1} kg cart moving at {v1} m/s collides and sticks to a {m2} kg cart moving at {v2} m/s on a frictionless track. What is their combined velocity after the collision?"
        expl = f"By momentum conservation, $v_f = (m_1 v_1 + m_2 v_2)/(m_1 + m_2) = ({m1}({v1}) + {m2}({v2}))/({m1} + {m2}) = {vf:g}$ m/s."
        cands = [f"{(v1 + v2) / 2:g} m/s", f"{v1:g} m/s", f"{vf * 2:g} m/s", f"{vf + 1:g} m/s", f"{vf / 2:g} m/s"]
        dists = []
        for c in cands:
            if c != f"{vf:g} m/s" and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        qs.append(q(f"p1-u5-inel-{i:02d}", 5, "collisions", elo, prompt, f"{vf:g} m/s", dists, expl))

    # Impulse J = m(vf - vi) (8)
    imp_cases = [
        (2, 4, 10, 1400), (3, 0, 8, 1400), (0.5, 10, -10, 1500), (0.2, 20, -15, 1550),
        (4, 6, -4, 1550), (1.5, 8, -4, 1600), (2, 12, 2, 1450), (5, 2, 10, 1450),
    ]
    for i, (m, vi, vf, elo) in enumerate(imp_cases, 1):
        j_val = abs(m * (vf - vi))
        prompt = f"A {m:g} kg ball initially moving at {vi} m/s has its velocity changed to {vf} m/s. What is the magnitude of the impulse delivered to the ball?"
        expl = f"Impulse magnitude is $|J| = |m(v_f - v_i)| = |{m:g}({vf} - {vi})| = {j_val:g}$ N*s."
        cands = [f"{abs(m * (vf + vi)):g} N*s", f"{j_val / 2:g} N*s", f"{j_val * 2:g} N*s", f"{abs(vf - vi):g} N*s"]
        dists = []
        for c in cands:
            if c != f"{j_val:g} N*s" and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        qs.append(q(f"p1-u5-imp-{i:02d}", 5, "impulse", elo, prompt, f"{j_val:g} N*s", dists, expl))

    # 5B. 9 core Unit 5 concepts x 3 = 27 (16 + 27 = 43)
    items = [
        ("airbag", "impulse", 1450, "Impulse-Momentum Theorem in airbags and crumple zones",
         "An airbag stops a driver's head over 0.15 s instead of 0.01 s on a rigid dashboard, dramatically reducing injury.",
         "keeps the required impulse $\\Delta p$ identical while extending collision time $\\Delta t$ to reduce average impact force $F_{\\text{avg}} = \\Delta p / \\Delta t$",
         "Reducing total impulse", "would require lowering the car's initial speed or mass before impact",
         "Elastic rebound", "Increasing force"),
        ("bounce-imp", "impulse", 1500, "Bouncing delivers greater impulse than sticking",
         "A rubber ball that rebounds off a wall at speed $-v$ experiences twice the impulse ($2mv$) of a clay ball of equal mass that sticks ($mv$).",
         "reverses the momentum vector, producing a larger change in momentum $\\Delta p = m(-v - v) = -2mv$",
         "Perfectly inelastic sticking", "stops the object at $v_f = 0$ with impulse magnitude only $mv$",
         "Conservation of KE", "Zero impulse"),
        ("el-vs-inel", "collisions", 1450, "Elastic vs inelastic collisions",
         "Two carts collide on a frictionless track and stick together; total momentum stays constant, but kinetic energy decreases.",
         "conserves BOTH momentum and kinetic energy in elastic collisions, whereas inelastic collisions conserve momentum only",
         "External impulse", "changes the total momentum of an open system",
         "Static friction", "Work-energy theorem"),
        ("recoil", "momentum-cons", 1450, "Recoil (explosion) from rest",
         "Two ice skaters of mass 40 kg and 80 kg push off each other from rest; the 40 kg skater glides away twice as fast in the opposite direction.",
         "keeps total system momentum at zero so the lighter object moves proportionally faster ($m_1 v_1 = -m_2 v_2$)",
         "Equal kinetic energies", "do NOT occur in recoil; the lighter object receives a larger share of the kinetic energy",
         "External net force", "Elastic collision"),
        ("ft-area", "impulse", 1450, "Area under a Force-Time ($F$ vs $t$) graph",
         "A bat applies a triangular force pulse peaking at 2,000 N over 0.004 s to a baseball, giving area 4.0 N*s.",
         "equals the net impulse $J$ and the exact change in momentum $\\Delta p$ of the object",
         "Area under a Force-Position graph", "equals the work $W$ done on the object",
         "Slope of $F(t)$", "Average power"),
        ("com-vel", "center-of-mass", 1550, "Constant velocity of center of mass in an isolated system",
         "A firework shell launched in a parabola explodes mid-air into 50 fragments; ignoring air resistance, the center of mass of all fragments continues along the exact same parabola.",
         "moves as if all mass were concentrated there and is unaffected by internal explosion or collision forces",
         "Individual fragment momentum", "changes abruptly due to internal explosion impulses",
         "Kinetic energy", "Rotational inertia"),
        ("equal-el", "collisions", 1500, "Head-on elastic collision of equal masses",
         "A moving billiard ball strikes an identical stationary billiard ball head-on elastically; the moving ball stops dead and the struck ball leaves at the original velocity.",
         "transfers 100% of momentum and kinetic energy by exchanging velocities between equal masses",
         "Perfectly inelastic collision", "leaves both equal masses moving together at half the initial speed",
         "Recoil", "External impulse"),
        ("2d-mom", "momentum-cons", 1550, "Independent x and y momentum conservation in 2D collisions",
         "Two hockey pucks collide at a glancing angle on frictionless ice and scatter at 30 degrees and -60 degrees.",
         "conserves total momentum separately along perpendicular $x$- and $y$-axes because momentum is a vector",
         "Scalar energy conservation", "adds kinetic energies without directional components",
         "Centripetal force", "Torque"),
        ("open-mom", "momentum-cons", 1500, "When is total momentum NOT conserved?",
         "A ball dropped from a building speeds up as it falls toward Earth; the ball-alone system gains downward momentum.",
         "changes whenever a nonzero net EXTERNAL impulse acts on the chosen system",
         "Closed isolated system", "conserves total momentum because all interaction forces are internal action-reaction pairs",
         "Elastic rebound", "Center of mass"),
    ]
    qs.extend(tri_pack(5, "p1-u5", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 6: Simple Harmonic Motion (43)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []
    # 6A. Period scaling for spring-mass T = 2*pi*sqrt(m/k) & pendulum T = 2*pi*sqrt(L/g) (16)
    shm_cases = [
        ("spring-mass system has its mass quadrupled (4m)", "2T", ["4T", "T/2", "T"], 1450, "Since $T = 2\\pi\\sqrt{m/k}$, quadrupling $m$ multiplies $T$ by $\\sqrt{4} = 2$."),
        ("spring-mass system has its spring constant quadrupled (4k)", "T/2", ["T/4", "2T", "T"], 1450, "Quadrupling $k$ divides $T$ by $\\sqrt{4} = 2$."),
        ("spring-mass system has its amplitude doubled (2A)", "T (unchanged)", ["2T", "4T", "T/2"], 1450, "In ideal SHM, period $T$ is completely independent of amplitude $A$."),
        ("spring-mass system is moved from Earth to the Moon (g/6)", "T (unchanged)", ["T times sqrt(6)", "T/6", "6T"], 1550, "Spring-mass period $T = 2\\pi\\sqrt{m/k}$ does not depend on $g$."),
        ("simple pendulum has its length quadrupled (4L)", "2T", ["4T", "T/2", "T"], 1450, "Since $T = 2\\pi\\sqrt{L/g}$, quadrupling $L$ doubles $T$."),
        ("simple pendulum has its bob mass doubled (2m)", "T (unchanged)", ["2T", "T times sqrt(2)", "T/2"], 1450, "Simple pendulum period $T = 2\\pi\\sqrt{L/g}$ is independent of bob mass."),
        ("simple pendulum is moved to a planet with gravity 4g", "T/2", ["2T", "T/4", "T"], 1500, "Increasing $g$ by 4 divides $T = 2\\pi\\sqrt{L/g}$ by $\\sqrt{4} = 2$."),
        ("spring-mass system has both mass and spring constant doubled (2m, 2k)", "T (unchanged)", ["2T", "4T", "T/2"], 1550, "The ratio $2m / (2k) = m/k$ is unchanged, so $T$ stays identical."),
        ("spring-mass system has amplitude tripled (3A), what happens to total mechanical energy E?", "9E", ["3E", "6E", "E (unchanged)"], 1550, "Total energy $E = \\frac{1}{2}kA^2$ scales quadratically with amplitude, so $3^2 = 9E$."),
        ("spring-mass system has amplitude doubled (2A), what happens to maximum speed?", "Doubles (2x)", ["Quadruples (4x)", "Unchanged (1x)", "Halves (0.5x)"], 1550, "From $\\frac{1}{2}kA^2 = \\frac{1}{2}mv_{\\max}^2$, $v_{\\max} = A\\sqrt{k/m}$ doubles."),
        ("spring-mass system has mass m = 4 kg and k = 100 N/m, what is its period T?", "0.4 pi seconds", ["0.2 pi seconds", "0.8 pi seconds", "5 pi seconds"], 1500, "$T = 2\\pi\\sqrt{4/100} = 2\\pi(0.2) = 0.4\\pi$ s."),
        ("spring-mass system has mass m = 1 kg and k = 16 N/m, what is its period T?", "0.5 pi seconds", ["0.25 pi seconds", "2 pi seconds", "4 pi seconds"], 1500, "$T = 2\\pi\\sqrt{1/16} = 2\\pi(0.25) = 0.5\\pi$ s."),
        ("simple pendulum has length L = 2.5 m (g = 10 m/s squared), what is its period T?", "pi seconds", ["2 pi seconds", "0.5 pi seconds", "4 pi seconds"], 1550, "$T = 2\\pi\\sqrt{2.5/10} = 2\\pi(0.5) = \\pi$ s."),
        ("oscillator completes 20 full cycles in 5.0 seconds, what is its period T?", "0.25 s", ["4.0 s", "0.20 s", "2.5 s"], 1400, "Period is time per cycle: $T = 5.0 / 20 = 0.25$ s."),
        ("oscillator has a frequency of 4.0 Hz, what is its period T?", "0.25 s", ["4.0 s", "0.50 s", "2.0 s"], 1400, "Period is the reciprocal of frequency: $T = 1 / f = 1 / 4.0 = 0.25$ s."),
        ("mass on a spring is at x = A/2, what fraction of its total mechanical energy is potential energy?", "1/4", ["1/2", "3/4", "1/8"], 1600, "Since $U = \\frac{1}{2}k(A/2)^2 = \\frac{1}{4}(\\frac{1}{2}kA^2)$, potential energy is $1/4$ of total energy."),
    ]
    for i, (cond, ans, dists, elo, expl) in enumerate(shm_cases, 1):
        prompt = f"In simple harmonic motion, if a {cond}, what is the result?"
        qs.append(q(f"p1-u6-shm-{i:02d}", 6, "shm-period-energy", elo, prompt, ans, dists, expl))

    # 6B. 9 core Unit 6 concepts x 3 = 27 (16 + 27 = 43)
    items = [
        ("restoring-f", "shm-kinematics", 1450, "Linear restoring force in SHM",
         "A mass on a frictionless spring experiences an acceleration $a = -(k/m)x$ always directed back toward equilibrium $x = 0$.",
         "drives simple harmonic motion by exerting a restoring force strictly proportional and opposite to displacement",
         "Constant force", "produces uniform parabolic acceleration rather than sinusoidal oscillation",
         "Kinetic friction", "Centripetal force"),
        ("eq-pos", "shm-kinematics", 1450, "Kinematics at the equilibrium position ($x = 0$)",
         "As a pendulum bob swings through the lowest point of its arc, its speed peaks while its tangential acceleration momentarily vanishes.",
         "maximizes speed and kinetic energy while restoring force, acceleration, and potential energy are zero",
         "Turning points ($x = \\pm A$)", "have zero velocity and maximum magnitude of restoring force, acceleration, and potential energy",
         "Damped decay", "Resonance"),
        ("turn-pt", "shm-kinematics", 1450, "Kinematics at the amplitude turning points ($x = \\pm A$)",
         "At maximum spring stretch $x = +A$, the block momentarily stops ($v = 0$) while experiencing its largest leftward acceleration.",
         "maximizes potential energy and acceleration magnitude while velocity and kinetic energy are zero",
         "Equilibrium crossing", "maximizes kinetic energy and speed while net restoring force is zero",
         "Uniform circular motion", "Terminal velocity"),
        ("vert-spring", "shm-springs", 1550, "Vertical vs horizontal spring-mass SHM",
         "Hanging a mass on a vertical spring shifts the equilibrium position downward by $mg/k$, yet the oscillation period remains $2\\pi\\sqrt{m/k}$.",
         "shifts only the static equilibrium point without changing the restoring stiffness $k$ or the period $T$",
         "Pendulum in an elevator", "changes effective $g$ and therefore changes the pendulum's period",
         "Inelastic collision", "Damping"),
        ("small-angle", "shm-pendulum", 1500, "Small-angle approximation for a simple pendulum",
         "A pendulum behaves as a true simple harmonic oscillator only for small angles (typically $< 15^\\circ$) where $\\sin\\theta \\approx \\theta$.",
         "linearizes the tangential gravitational restoring force $-mg\\sin\\theta$ so period becomes independent of amplitude",
         "Large-angle swing", "produces a slightly longer period than $2\\pi\\sqrt{L/g}$ because $\\sin\\theta < \\theta$",
         "Spring saturation", "Damped resonance"),
        ("shm-energy", "shm-energy", 1450, "Continuous KE-PE exchange in undamped SHM",
         "During each cycle of an ideal spring-mass oscillator, kinetic and potential energy trade back and forth while their sum $\\frac{1}{2}kA^2$ stays constant.",
         "conserves total mechanical energy at all positions via $\\frac{1}{2}mv^2 + \\frac{1}{2}kx^2 = \\frac{1}{2}kA^2$",
         "Damped oscillation", "loses mechanical energy over time to drag or friction, shrinking amplitude",
         "External impulse", "Work-energy loss"),
        ("phase-shift", "shm-graphs", 1500, "Phase relationship between $x(t)$, $v(t)$, and $a(t)$",
         "When a block is released from rest at $x = +A$, $x(t)$ is a cosine curve, $v(t)$ is a negative sine curve, and $a(t)$ is an inverted cosine curve.",
         "places acceleration 180 degrees out of phase with position ($a \\propto -x$) and velocity 90 degrees ahead of position",
         "In-phase motion", "would have acceleration and position peaking with the same sign, causing runaway instability",
         "Constant velocity", "Linear slope"),
        ("series-par", "shm-springs", 1600, "Two identical springs in parallel vs series",
         "Connecting two identical springs side-by-side (parallel) doubles effective stiffness to $2k$, reducing period by $1/\\sqrt{2}$.",
         "adds spring constants in parallel ($k_{\\text{eff}} = k_1 + k_2$) and reduces stiffness in series ($1/k_{\\text{eff}} = 1/k_1 + 1/k_2$)",
         "Doubling mass", "increases period by $\\sqrt{2}$ without altering spring stiffness",
         "Changing amplitude", "Moving to the Moon"),
        ("shm-collision", "shm-energy", 1600, "Adding mass to a spring oscillator at equilibrium vs turning point",
         "Dropping clay onto an oscillating block at $x = 0$ loses kinetic energy in the inelastic collision and shrinks amplitude, whereas dropping it at $x = A$ (where $v = 0$) keeps amplitude unchanged.",
         "preserves total energy $U = \\frac{1}{2}kA^2$ only if mass is added at a turning point where velocity is zero",
         "Increasing period", "always occurs whenever mass increases, regardless of where in the cycle it is added",
         "Elastic bounce", "Constant frequency"),
    ]
    qs.extend(tri_pack(6, "p1-u6", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 7: Torque and Rotational Motion (42)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []
    # 7A. Torque, rotational kinematics, I*alpha, angular momentum conservation (15)
    torq_cases = [
        (0.5, 20, 90, 1400), (0.4, 25, 90, 1400), (2.0, 15, 30, 1500), (1.0, 40, 30, 1500), (0.5, 30, 90, 1450),
    ]
    for i, (r, f_val, ang, elo) in enumerate(torq_cases, 1):
        tau = round(r * f_val * math.sin(math.radians(ang)), 2)
        prompt = f"A {f_val} N force is applied to a wrench at distance $r = {r}$ m from the pivot at an angle of {ang} degrees to the lever arm. What is the magnitude of the torque?"
        expl = f"Torque is $\\tau = r F \\sin\\theta = ({r})({f_val})\\sin({ang}^\\circ) = {tau:g}$ N*m."
        cands = [f"{round(r * f_val, 2):g} N*m", f"{round(tau * 2, 2):g} N*m", f"{round(tau / 2, 2):g} N*m", f"{round(f_val / r, 2):g} N*m", f"{round(tau * 1.5, 2):g} N*m"]
        dists = []
        for c in cands:
            if c != f"{tau:g} N*m" and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        qs.append(q(f"p1-u7-tau-{i:02d}", 7, "torque", elo, prompt, f"{tau:g} N*m", dists, expl))

    # Angular momentum conservation I1 w1 = I2 w2 (5)
    angm_cases = [
        (4.0, 3.0, 2.0, 1450), (6.0, 2.0, 3.0, 1450), (5.0, 4.0, 2.0, 1500),
        (3.0, 6.0, 9.0, 1500), (8.0, 1.5, 2.0, 1550),
    ]
    for i, (i1, w1, i2, elo) in enumerate(angm_cases, 1):
        w2 = round(i1 * w1 / i2, 2)
        prompt = f"A spinning figure skater with rotational inertia $I_1 = {i1:g}\\text{{ kg}}\\cdot\\text{{m}}^2$ rotates at $\\omega_1 = {w1:g}$ rad/s, then changes posture to $I_2 = {i2:g}\\text{{ kg}}\\cdot\\text{{m}}^2$. What is the new angular velocity $\\omega_2$?"
        expl = f"By angular momentum conservation ($I_1 \\omega_1 = I_2 \\omega_2$), $\\omega_2 = ({i1:g})({w1:g}) / {i2:g} = {w2:g}$ rad/s."
        qs.append(q(f"p1-u7-angm-{i:02d}", 7, "angular-momentum", elo, prompt, f"{w2:g} rad/s",
                    [f"{w1:g} rad/s", f"{round(w2 * 1.5, 2):g} rad/s", f"{round(w2 * 2, 2):g} rad/s"], expl))

    # Newton's 2nd Law for rotation alpha = tau / I (5)
    rot2_cases = [
        (12, 3, 1450), (20, 4, 1450), (15, 5, 1450), (30, 6, 1500), (18, 2, 1500),
    ]
    for i, (tau, inert, elo) in enumerate(rot2_cases, 1):
        alpha = tau / inert
        prompt = f"A net torque of {tau} N*m acts on a flywheel with rotational inertia $I = {inert}\\text{{ kg}}\\cdot\\text{{m}}^2$. What is its angular acceleration $\\alpha$?"
        expl = f"Using $\\alpha = \\tau_{{\\text{{net}}}} / I = {tau} / {inert} = {alpha:g}\\text{{ rad/s}}^2$."
        qs.append(q(f"p1-u7-alpha-{i:02d}", 7, "rotational-dynamics", elo, prompt, f"{alpha:g} rad/s squared",
                    [f"{tau * inert:g} rad/s squared", f"{alpha / 2:g} rad/s squared", f"{alpha * 2:g} rad/s squared"], expl))

    # 7B. 9 core Unit 7 concepts x 3 = 27 (15 + 27 = 42)
    items = [
        ("rot-inert", "rotational-inertia", 1450, "Rotational inertia ($I = \\sum m r^2$) mass distribution",
         "A hollow hoop ($I = MR^2$) has twice the rotational inertia of a solid disk ($I = \\frac{1}{2}MR^2$) of identical mass and radius.",
         "depends quadratically on how far mass is distributed from the axis of rotation, not just total mass",
         "Translational mass", "depends solely on total matter regardless of shape or mass distribution",
         "Angular velocity", "Torque"),
        ("roll-race", "rotational-energy", 1550, "Rolling race down an incline (solid sphere vs hoop)",
         "A solid sphere ($I = \\frac{2}{5}MR^2$) and a hollow hoop ($I = MR^2$) roll without slipping from rest down the same ramp; the solid sphere reaches the bottom first.",
         "puts a smaller fraction of $mgh$ into rotational kinetic energy when $I/(MR^2)$ is smaller, leaving more for translational speed",
         "Sliding frictionless block", "converts 100% of $mgh$ into translational kinetic energy and beats all rolling objects",
         "Static equilibrium", "Angular impulse"),
        ("skater-ke", "angular-momentum", 1600, "Rotational kinetic energy increases when a skater pulls arms in",
         "When a spinning skater pulls her arms inward, her angular momentum $L = I\\omega$ stays constant while her rotational kinetic energy $K = L^2 / (2I)$ increases.",
         "increases rotational kinetic energy because the skater's muscles do positive internal work pulling mass inward",
         "Constant angular momentum", "is conserved because no net external torque acts on the skater",
         "Negative friction work", "Static equilibrium"),
        ("stat-eq", "torque", 1500, "Conditions for static equilibrium",
         "A uniform beam rests horizontally on two supports while holding a heavy crate.",
         "requires BOTH zero net force ($\\sum F = 0$) AND zero net torque ($\\sum \\tau = 0$) about any chosen pivot",
         "Translational equilibrium alone", "allows an object to have zero net force while still spinning with nonzero net torque (a force couple)",
         "Rolling without slipping", "Angular impulse"),
        ("roll-no-slip", "rotational-kinematics", 1500, "Rolling without slipping ($v = \\omega R$)",
         "A bicycle wheel rolls smoothly along a road; the bottom contact point is momentarily at rest relative to the ground, so static friction acts without dissipating energy.",
         "links translational and angular motion via $v = \\omega R$ and $a = \\alpha R$ using static friction",
         "Slipping / skidding", "involves kinetic friction that dissipates mechanical energy into heat",
         "Free fall", "Simple harmonic motion"),
        ("ang-imp", "angular-momentum", 1500, "Angular impulse-momentum theorem ($\\Delta L = \\tau \\Delta t$)",
         "A constant net torque of 5 N*m applied to a merry-go-round for 4 s increases its angular momentum by $20\\text{{ kg}}\\cdot\\text{{m}}^2/\\text{s}$.",
         "equals the area under a torque-time graph and directly gives the change in angular momentum",
         "Rotational work", "equals $\\tau \\Delta\\theta$ and changes rotational kinetic energy",
         "Rotational inertia", "Centripetal force"),
        ("point-angm", "angular-momentum", 1550, "Angular momentum of a particle moving in a straight line ($L = r_\\perp m v$)",
         "A clay ball flying horizontally hits and sticks to the end of a pivoted hanging rod, causing the rod-clay system to swing.",
         "gives a linearly moving particle nonzero angular momentum about an off-line pivot, which is conserved during the collision",
         "Linear momentum conservation", "fails in a pivoted collision because the pivot exerts an external impulsive force on the rod",
         "Kinetic energy conservation", "Static equilibrium"),
        ("lever-arm", "torque", 1400, "Zero torque when line of action passes through the pivot",
         "Pushing directly on a door's hinges or pulling straight outward along the door produces zero rotation.",
         "yields zero lever arm ($r_\\perp = r \\sin 0^\\circ = 0$) and therefore zero torque regardless of force magnitude",
         "Perpendicular force at the outer edge", "maximizes lever arm and produces maximum torque for a given force",
         "Rotational inertia", "Static friction"),
        ("rot-work", "rotational-energy", 1500, "Rotational kinetic energy ($K_{\\text{rot}} = \\frac{1}{2}I\\omega^2$)",
         "Doubling the angular speed $\\omega$ of a flywheel quadruples its stored rotational kinetic energy.",
         "scales linearly with rotational inertia $I$ and quadratically with angular velocity $\\omega$",
         "Angular momentum", "scales linearly with both $I$ and $\\omega$ ($L = I\\omega$)",
         "Torque", "Angular acceleration"),
    ]
    qs.extend(tri_pack(7, "p1-u7", items))
    return qs


def main() -> None:
    questions = (
        build_unit1() + build_unit2() + build_unit3() + build_unit4()
        + build_unit5() + build_unit6() + build_unit7()
    )
    validate_batch(questions, expected_count=300, expected_units=7, min_hard=290)
    write_seed_sql(
        OUT,
        "Seed 300 verified, CED-aligned AP Physics 1 questions across all 7 units (mostly hard, Elo 1350-1650).",
        questions,
    )


if __name__ == "__main__":
    main()
