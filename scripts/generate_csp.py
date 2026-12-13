"""Generate and verify 300 original AP Computer Science Principles questions across all 5 CED units."""

from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-csp"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213180500_seed_ap_csp_300.sql"


def q(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


# ---------------------------------------------------------------------------
# Unit 1: Creative Development (60)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []
    # 20 core Big Idea 1 concepts x 3 exam angles = 60
    u1 = [
        ("logic-err", "errors", 1400, "Logic error",
         "A program compiles and runs without crashing, but prints the average of a list by dividing by `LENGTH(list) - 1` instead of `LENGTH(list)`.",
         "produces unintended or incorrect output while running to completion without crashing",
         "Syntax error", "violates the programming language's grammar rules and prevents execution",
         "Runtime error", "Overflow error"),
        ("runtime-err", "errors", 1400, "Runtime error",
         "A program passes syntax checks and starts running, then crashes mid-execution when it attempts to divide by zero or access an out-of-bounds list index.",
         "halts execution unexpectedly when an illegal operation occurs during program run",
         "Logic error", "completes normally while returning an incorrect result",
         "Syntax error", "Round-off error"),
        ("overflow-err", "errors", 1450, "Overflow error",
         "An 8-bit unsigned integer counter holding `255` is incremented by `1` and wraps around to `0`.",
         "occurs when a computed value exceeds the maximum range representable by its fixed number of bits",
         "Round-off error", "results from imprecise binary representation of repeating floating-point fractions like `0.1`",
         "Syntax error", "Logic error"),
        ("roundoff", "errors", 1450, "Round-off error",
         "In a financial app, computing `0.1 + 0.2` in binary floating-point yields slightly more than `0.3` (causing `0.1 + 0.2 == 0.3` to evaluate to `false`).",
         "arises because fixed-width binary floating-point cannot represent all decimal fractions exactly",
         "Overflow error", "occurs when an integer exceeds its maximum bit-width",
         "Syntax error", "Compile-time error"),
        ("iterative", "development", 1350, "Iterative development process",
         "A team builds a basic prototype, gathers user feedback, refines the design, and repeats the cycle several times before release.",
         "improves a program through repeated cycles of prototyping, testing, and user feedback",
         "Waterfall development", "completes each phase strictly once in a rigid sequence without revisiting earlier stages",
         "Code obfuscation", "Lossy compression"),
        ("incremental", "development", 1400, "Incremental development process",
         "A developer implements and tests the login feature first, then adds and tests the search bar, then adds and tests notifications one piece at a time.",
         "breaks a large program into small functional pieces that are coded and tested sequentially",
         "Big-bang integration", "writes the entire codebase before running any tests",
         "Heuristic approximation", "Parallel execution"),
        ("pair-prog", "collaboration", 1350, "Pair programming",
         "Two programmers share one workstation: the 'driver' writes code while the 'navigator' reviews each line for edge cases and design clarity, swapping roles often.",
         "reduces bugs and incorporates diverse perspectives by pairing active coding with real-time review",
         "Crowdsourcing", "solicits micro-contributions from thousands of distributed public volunteers",
         "Unit testing", "Code refactoring"),
        ("boundary", "testing", 1450, "Boundary (edge-case) testing",
         "To test a function that grants a discount for ages `18` to `65` inclusive, a QA engineer specifically tests inputs `17`, `18`, `65`, and `66`.",
         "targets values right at and just outside conditional thresholds where off-by-one bugs hide",
         "Random fuzzing", "supplies purely unstructured random bytes",
         "Syntax checking", "Benchmarking"),
        ("doc-comments", "documentation", 1350, "Program documentation and comments",
         "A team writes clear docstrings describing each procedure's parameters, return values, and preconditions before handing the code to new maintainers.",
         "improves readability, maintainability, and team collaboration without changing runtime behavior",
         "Compiler optimization", "rewrites machine instructions to execute faster",
         "Encryption", "Abstraction"),
        ("event-driven", "design", 1400, "Event-driven programming",
         "A mobile game remains idle until a user taps the screen, tilts the accelerometer, or a timer expires, triggering specific callback handlers.",
         "executes code blocks in response to asynchronous user or system events rather than a single linear script",
         "Batch processing", "runs a fixed sequence of jobs offline without interactive input",
         "Recursion", "Sequential search"),
        ("user-input", "design", 1400, "Input validation",
         "Before calculating a square root, a program checks whether the user entered a negative number and prompts for a valid non-negative input.",
         "prevents runtime crashes and invalid state by checking external inputs against program constraints",
         "Data compression", "shrinks file size for storage or transmission",
         "Procedural abstraction", "Parallelization"),
        ("collab-div", "collaboration", 1350, "Diverse collaborative teams",
         "Including accessibility specialists and users from varied backgrounds during app design uncovers color-contrast and screen-reader barriers early.",
         "reduces blind spots and bias by bringing varied perspectives to problem formulation and testing",
         "Groupthink", "suppresses dissent in favor of rapid unanimity",
         "Isolation", "Proprietary lock-in"),
        ("specs", "design", 1400, "Program requirements and specifications",
         "Before writing code, developers interview stakeholders to define exact inputs, outputs, latency targets, and privacy constraints.",
         "establishes clear behavioral criteria that guide design and verify whether the finished program succeeds",
         "Debugging", "locates and fixes defects after code is already written",
         "Compilation", "Packet routing"),
        ("abstraction", "design", 1400, "Procedural abstraction",
         "A programmer calls `sortScores(list)` throughout an app without needing to know whether it internally uses merge sort or insertion sort.",
         "manages complexity by hiding implementation details behind a reusable named interface",
         "Redundancy", "duplicates hardware paths for fault tolerance",
         "Obfuscation", "Lossy encoding"),
        ("ack-code", "collaboration", 1400, "Acknowledging external code",
         "A student imports an open-source graphing library and cites the original author and license in the program comments.",
         "upholds academic integrity and open-source license terms when reusing existing code",
         "Plagiarism", "presents another author's code as original work without attribution",
         "Encryption", "Debugging"),
        ("trace-table", "testing", 1400, "Hand-tracing with a trace table",
         "To find why a loop exits one iteration early, a student tracks each variable's value step-by-step in a table.",
         "exposes logic errors by making intermediate state transitions explicit",
         "Syntax linting", "checks only punctuation and keyword spelling",
         "Compression", "Load balancing"),
        ("modularity", "design", 1400, "Modular program design",
         "Separating user interface, database queries, and scoring math into distinct modules lets one bug fix update the whole app cleanly.",
         "reduces code duplication and localizes changes by decomposing systems into independent components",
         "Monolithic scripting", "places all logic in one tightly coupled global block",
         "Overflow", "Phishing"),
        ("api-use", "design", 1400, "Application Programming Interface (API)",
         "A weather app fetches live forecast data by sending structured requests to a public meteorological service's documented endpoints.",
         "defines a standardized contract allowing separate software systems to exchange data and functionality",
         "Firewall", "blocks unauthorized network packets",
         "Compiler", "Router"),
        ("refactor", "development", 1400, "Code refactoring",
         "A developer simplifies three duplicated 20-line loops into one parameterized procedure while keeping every test output identical.",
         "improves internal code structure and maintainability without altering external behavior",
         "Feature creep", "adds unrequested functionality that increases complexity",
         "Debugging", "Lossy compression"),
        ("test-cases", "testing", 1450, "Limitations of testing",
         "Passing 50 unit tests increases confidence in a sorting function, yet cannot by itself mathematically prove the function is bug-free for all possible inputs.",
         "shows that testing can demonstrate the presence of bugs but rarely proves their total absence across infinite inputs",
         "Formal verification", "uses mathematical proof to establish correctness for all inputs",
         "Syntax checking", "Runtime profiling"),
    ]
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in u1:
        qs.append(q(f"csp-u1-{slug}-app", 1, topic, elo, f"{scen}\n\nWhich AP CSP concept BEST describes this?", cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"csp-u1-{slug}-mech", 1, topic, min(1650, elo + 50), f"In software development, what is the primary characteristic of **{cname}**?", f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It only applies to hardware routers"], f"{cname} {mech}."))
        qs.append(q(f"csp-u1-{slug}-diff", 1, topic, min(1650, elo + 100), f"How does **{contrast}** differ from **{cname}**?", f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} are identical terms", f"{contrast} is a type of {d2}"], f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Data (60)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    # 2A. Binary -> Decimal & Decimal -> Binary (24)
    vals = [19, 27, 37, 45, 53, 61, 74, 83, 91, 105, 118, 133, 142, 155, 169, 181, 197, 206, 213, 227, 234, 241, 249, 253]
    for i, n in enumerate(vals, 1):
        bstr = format(n, "08b")
        if i % 2 == 1:
            prompt = f"What is the decimal (base-10) equivalent of the 8-bit unsigned binary number `{bstr}`?"
            expl = f"Sum the powers of 2 where bits are `1` in `{bstr}` to get `{n}`."
            qs.append(q(f"csp-u2-bin2dec-{i:02d}", 2, "binary-numbers", 1350 + (i % 4) * 50,
                        prompt, str(n), [str(n + 2), str(n - 1), str(n ^ 4)], expl))
        else:
            prompt = f"Which 8-bit unsigned binary sequence represents the decimal number `{n}`?"
            expl = f"Converting `{n}` by subtracting powers of 2 (`128, 64, 32, 16, 8, 4, 2, 1`) yields `{bstr}`."
            qs.append(q(f"csp-u2-dec2bin-{i:02d}", 2, "binary-numbers", 1400 + (i % 4) * 50,
                        prompt, f"`{bstr}`", [f"`{format(n ^ 2, '08b')}`", f"`{format(n ^ 8, '08b')}`", f"`{format(n ^ 16, '08b')}`"], expl))

    # 2B. Bit-width capacity: adding k bits multiplies representable values by 2^k (18)
    for i, (n_bits, add_bits) in enumerate([
        (4, 1), (5, 1), (6, 2), (7, 2), (8, 1), (8, 2), (8, 3), (10, 2), (12, 3),
        (16, 1), (16, 2), (6, 3), (5, 2), (9, 2), (10, 3), (4, 3), (7, 3), (12, 2),
    ], 1):
        mult = 2**add_bits
        prompt = f"A system upgrades an identifier field from `{n_bits}` bits to `{n_bits + add_bits}` bits. How many times as many unique values can the new field represent?"
        expl = f"Each additional bit doubles representable combinations, so adding `{add_bits}` bits multiplies capacity by $2^{{{add_bits}}} = {mult}$."
        qs.append(q(f"csp-u2-bitcap-{i:02d}", 2, "binary-capacity", 1450 + (i % 4) * 50,
                    prompt, f"{mult} times as many", [f"{add_bits} times as many", f"{2 ** (add_bits + 1)} times as many", f"{n_bits + add_bits} more values"], expl))

    # 2C. Lossless vs Lossy compression & Metadata (18)
    comp = [
        ("lossless-med", 1450, "A hospital archives MRI scans that must be reconstructed bit-for-bit identically for future diagnosis. Which compression type is required?",
         "Lossless compression", ["Lossy compression", "Downsampling", "Hash truncation"]),
        ("lossy-stream", 1400, "A music streaming app needs to minimize mobile bandwidth while keeping audio sounding nearly identical to human ears. Which compression is best?",
         "Lossy compression", ["Lossless compression", "Uncompressed WAV", "Run-length encoding only"]),
        ("meta-photo", 1400, "A smartphone JPEG stores GPS coordinates, camera shutter speed, and timestamp alongside the image pixels. What is this extra information called?",
         "Metadata", ["Lossy payload", "Bitmask", "Source code"]),
        ("corr-caus", 1450, "A city dataset shows ice cream sales and drowning incidents both peak in July. What is the most valid conclusion?",
         "Correlation does not imply causation; a confounding variable (summer heat) likely drives both",
         ["Ice cream consumption causes drownings", "Drownings increase demand for ice cream", "The dataset must contain overflow errors"]),
        ("clean-data", 1400, "Survey responses for 'State' include `CA`, `Calif.`, `california`, and `CA `. What step is needed before counting responses by state?",
         "Data cleaning and standardization", ["Lossy compression", "Binary overflow", "Asymmetric encryption"]),
        ("hex-rgb", 1450, "Web colors like `#FF0080` use hexadecimal (base-16) instead of binary. How many bits does a single hexadecimal digit represent?",
         "4 bits", ["8 bits", "16 bits", "2 bits"]),
    ]
    for i, (slug, elo, prompt, ans, dists) in enumerate(comp, 1):
        qs.append(q(f"csp-u2-comp-{i:02d}", 2, "data-compression", elo, prompt, ans, dists, f"Core data principle: {ans}."))
    # 12 Hex -> Decimal conversions
    hex_vals = [0x1A, 0x2F, 0x3C, 0x4B, 0x5E, 0x6D, 0x7A, 0x8F, 0x9C, 0xA5, 0xB4, 0xC8]
    for i, hv in enumerate(hex_vals, 1):
        hstr = format(hv, "X")
        prompt = f"What is the decimal (base-10) equivalent of the hexadecimal (base-16) number `{hstr}`?"
        expl = f"Multiply the 16s digit by `16` and add the 1s digit (`A=10..F=15`) to get `{hv}`."
        qs.append(q(f"csp-u2-hex-{i:02d}", 2, "hexadecimal", 1450 + (i % 3) * 50,
                    prompt, str(hv), [str(hv + 16), str(hv - 10), str(hv + 1)], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Algorithms and Programming (60)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []
    # 3A. AP CSP 1-indexed list & MOD tracing (20)
    for i in range(1, 21):
        lst = [i + 2, i + 5, i + 8, i + 11, i + 14]
        k = (i % 4) + 2
        ans = sum(v for v in lst if v % k == 0)
        prompt = (
            f"In AP CSP pseudocode, `nums` is `{lst}` (1-indexed). What is `total` after running:\n\n"
            f"`total <- 0; FOR EACH x IN nums {{ IF (x MOD {k} = 0) {{ total <- total + x }} }}`"
        )
        expl = f"Sum only elements of `{lst}` evenly divisible by `{k}` (`x MOD {k} = 0`), giving `{ans}`."
        qs.append(q(f"csp-u3-pseudo-{i:02d}", 3, "pseudocode-tracing", 1400 + (i % 4) * 50,
                    prompt, str(ans), [str(sum(lst)), str(sum(1 for v in lst if v % k == 0)), str(ans + k)], expl))

    # 3B. Binary search vs linear search worst-case comparisons (20)
    ns = [16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000, 100000]
    for i, n in enumerate(ns, 1):
        bmax = math.floor(math.log2(n)) + 1
        prompt = f"A sorted list contains `{n}` elements. What is the maximum number of elements binary search must inspect to determine whether a target value is in the list?"
        expl = f"Binary search cuts the search space in half each step, taking at most $\\lfloor \\log_2({n}) \\rfloor + 1 = {bmax}$ inspections."
        qs.append(q(f"csp-u3-binsearch-{i:02d}", 3, "searching", 1450 + (i % 4) * 50,
                    prompt, str(bmax), [str(n), str(n // 2), str(bmax - 1)], expl))

    # 3C. Reasonable vs Unreasonable time, Heuristics, Undecidable problems (20)
    alg_c = [
        ("poly-exp", 1450, "Algorithm A runs in $n^2$ steps and Algorithm B runs in $2^n$ steps. How are their runtimes classified in AP CSP?",
         "Algorithm A runs in reasonable (polynomial) time; Algorithm B runs in unreasonable (exponential) time",
         ["Both run in reasonable time", "Algorithm B is faster for all large n", "Algorithm A is undecidable"]),
        ("heuristic", 1450, "Finding the exact shortest route visiting 50 cities takes unreasonable exponential time. What approach finds a 'good enough' route quickly?",
         "Using a heuristic algorithm", ["Switching to a faster programming language", "Using lossless compression", "Running binary search"]),
        ("undecidable", 1500, "What is an undecidable problem (such as the Halting Problem)?",
         "A problem for which no algorithm can ever be constructed that always gives a correct yes-or-no answer for every possible input",
         ["A problem that takes more than one second to run", "A problem that has not yet been solved by current hardware", "A problem that requires floating-point arithmetic"]),
        ("sim-limit", 1400, "Why do climate and flight simulations intentionally omit certain real-world details?",
         "Simplifying abstractions keep computation tractable while still modeling the system's essential behavior",
         ["Simulations cannot use random numbers", "Omitting details eliminates all rounding error", "Computers cannot store floating-point numbers"]),
        ("1-indexed", 1450, "In AP CSP pseudocode, `myList <- [10, 20, 30, 40]`. What is `myList[2]`?",
         "20", ["30", "10", "IndexOutOfBounds"]),
    ]
    for i, (slug, elo, prompt, ans, dists) in enumerate(alg_c, 1):
        qs.append(q(f"csp-u3-theory-{i:02d}", 3, "algorithm-efficiency", elo, prompt, ans, dists,
                    f"AP CSP exam reference principle: {ans} (note that AP CSP pseudocode lists are 1-indexed)."))

    # 15 REPEAT UNTIL loop trace items
    for i in range(1, 16):
        step = (i % 4) + 2
        limit = step * (i + 3)
        iters = math.ceil(limit / step)
        prompt = f"In AP CSP pseudocode, `c <- 0; x <- 0; REPEAT UNTIL (x >= {limit}) {{ x <- x + {step}; c <- c + 1 }}`. What is `c` when the loop ends?"
        expl = f"`x` increases by `{step}` each iteration until `x >= {limit}`, which takes `{iters}` iterations."
        qs.append(q(f"csp-u3-repeat-{i:02d}", 3, "loops", 1400 + (i % 4) * 50,
                    prompt, str(iters), [str(iters - 1), str(iters + 1), str(limit)], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Computer Systems and Networks (60)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []
    # 4A. Parallel vs Sequential speedup calculations (30)
    # Tasks [t1, t2, t3, t4] on 2 processors -> min parallel time = max(sum_A, sum_B), speedup = seq / par
    par_cases = [
        ([20, 30, 40, 10], 50, 1450), ([15, 25, 35, 25], 50, 1450), ([10, 20, 30, 60], 60, 1500),
        ([12, 18, 24, 36], 48, 1500), ([5, 15, 25, 35], 40, 1450), ([10, 10, 20, 40], 40, 1500),
        ([8, 12, 16, 24], 32, 1450), ([14, 16, 20, 50], 50, 1500), ([9, 11, 20, 20], 30, 1450),
        ([6, 14, 20, 40], 40, 1500), ([15, 15, 30, 60], 60, 1500), ([10, 30, 40, 80], 80, 1550),
        ([5, 10, 15, 30], 30, 1450), ([20, 20, 20, 60], 60, 1500), ([12, 16, 22, 50], 50, 1500),
    ]
    for i, (tasks, opt_par, elo) in enumerate(par_cases, 1):
        seq = sum(tasks)
        speedup = round(seq / opt_par, 2)
        ans_str = str(int(speedup)) if speedup == int(speedup) else str(speedup)
        prompt = (
            f"Four independent tasks take `{tasks}` seconds respectively. "
            f"What is the minimum total execution time (in seconds) if they run on 2 parallel processors?"
        )
        expl = f"Partition `{tasks}` across 2 processors to minimize the heavier load; the optimal parallel time is `{opt_par}` seconds (versus `{seq}`s sequential)."
        qs.append(q(f"csp-u4-par-{i:02d}", 4, "parallel-computing", elo, prompt, str(opt_par),
                    [str(seq), str(seq // 2 + 5), str(max(tasks) + min(tasks))], expl))

        prompt2 = (
            f"For a job with task durations `{tasks}`, a sequential program takes `{seq}` seconds to complete, while a parallel version takes `{opt_par}` seconds. "
            f"What is the speedup of the parallel solution?"
        )
        expl2 = f"Speedup equals sequential time divided by parallel time: `{seq} / {opt_par} = {ans_str}`."
        qs.append(q(f"csp-u4-speedup-{i:02d}", 4, "parallel-computing", elo, prompt2, ans_str,
                    [str(seq - opt_par), str(round(opt_par / seq, 2)), str(seq + opt_par)], expl2))

    # 4B. Internet protocols, routing, fault tolerance (30: 10 concepts x 3)
    net = [
        ("fault-tol", "fault-tolerance", 1400, "Internet fault tolerance",
         "When a fiber-optic cable between two cities is cut, packets automatically reroute across alternate redundant paths.",
         "keeps a network operational despite component failures by providing multiple redundant paths",
         "Single point of failure", "causes the entire network to fail if one critical link goes down",
         "Bandwidth throttling", "DNS spoofing"),
        ("tcp", "protocols", 1450, "TCP (Transmission Control Protocol)",
         "A web browser receives out-of-order packets for a PDF download, requests retransmission of one missing packet, and reassembles the file intact.",
         "guarantees reliable, ordered delivery of packets with error-checking and retransmission",
         "UDP", "prioritizes low-latency streaming by sending packets without retransmission guarantees",
         "DNS", "HTTP"),
        ("dns", "protocols", 1400, "DNS (Domain Name System)",
         "Typing `easyap.org` into a browser queries a distributed hierarchy of servers to obtain the numeric IP address `198.51.100.42`.",
         "translates human-readable domain names into machine-routable IP addresses",
         "HTTP", "defines how web browsers request and receive web pages",
         "IP", "TLS"),
        ("ip-packet", "protocols", 1400, "Packet switching",
         "A large email is split into small numbered packets that travel independently across different routers and reassemble at the destination.",
         "breaks data into small packets routed dynamically across shared links for efficiency and resilience",
         "Circuit switching", "reserves a single dedicated physical path for the entire duration of a call",
         "DNS lookup", "Symmetric encryption"),
        ("bandwidth", "networks", 1400, "Bandwidth versus latency",
         "A satellite link can transfer 100 Mbps (high capacity) yet takes 600 milliseconds for a single ping to arrive (high delay).",
         "distinguishes maximum data throughput per second (bandwidth) from travel delay (latency)",
         "Redundancy", "adds backup paths to survive link failures",
         "Scalability", "Compression"),
        ("scalability", "networks", 1400, "Internet scalability (IPv6)",
         "As billions of phones and IoT sensors joined the Internet, IPv4's 32-bit address space ran out, prompting adoption of 128-bit IPv6.",
         "allows a system to expand smoothly to handle rapidly growing numbers of connected devices",
         "Fault tolerance", "focuses on surviving hardware failures rather than growth",
         "Lossy compression", "Digital divide"),
        ("http-tls", "protocols", 1450, "HTTPS / TLS",
         "Before sending a credit card number to an online store, the browser verifies the site's digital certificate and encrypts the HTTP session.",
         "secures web communication by combining HTTP with cryptographic authentication and encryption",
         "Plain HTTP", "transmits web requests and responses in unencrypted plaintext",
         "DNS", "UDP"),
        ("distributed", "parallel-computing", 1450, "Distributed computing",
         "A protein-folding project splits work across 50,000 volunteer home computers connected over the Internet.",
         "coordinates multiple independent networked computers to solve problems too large for one machine",
         "Sequential computing", "executes instructions one after another on a single processor",
         "Multicore local threading", "Packet switching"),
        ("open-std", "protocols", 1400, "Open Internet standards (IETF)",
         "Smartphones, laptops, and servers built by competing manufacturers communicate seamlessly because they all implement public TCP/IP protocols.",
         "enable interoperability across diverse hardware and software vendors without proprietary lock-in",
         "Proprietary protocols", "restrict compatibility to a single vendor's ecosystem",
         "DDoS attacks", "Keylogging"),
        ("amdahl", "parallel-computing", 1500, "Sequential bottleneck limit",
         "Even with 1,000 processors, a program whose 10-second startup phase cannot be parallelized can never run faster than 10 seconds.",
         "caps maximum parallel speedup according to the irreducible sequential portion of a program",
         "Linear speedup", "assumes runtime drops strictly proportionally to processor count with zero sequential overhead",
         "Bandwidth limit", "Overflow error"),
    ]
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in net:
        qs.append(q(f"csp-u4-{slug}-app", 4, topic, elo, f"{scen}\n\nWhich networking/computing concept BEST explains this?", cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"csp-u4-{slug}-mech", 4, topic, min(1650, elo + 50), f"What is the primary role of **{cname}**?", f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It only applies to offline spreadsheets"], f"{cname} {mech}."))
        qs.append(q(f"csp-u4-{slug}-diff", 4, topic, min(1650, elo + 100), f"How does **{contrast}** differ from **{cname}**?", f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} are synonyms", f"{contrast} is a form of {d2}"], f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Impact of Computing (60)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    # 20 core Big Idea 5 concepts x 3 = 60
    u5 = [
        ("dig-divide", "digital-divide", 1400, "Digital divide",
         "Rural and low-income students without home broadband struggle to complete online coursework compared to peers with gigabit fiber.",
         "refers to unequal access to computing devices, high-speed Internet, and digital literacy across socioeconomic or geographic groups",
         "Net neutrality", "requires ISPs to treat all internet traffic equally",
         "Crowdsourcing", "Open source"),
        ("alg-bias", "bias", 1450, "Algorithmic bias",
         "A hiring model trained on ten years of historical resumes from a male-dominated firm systematically scores female applicants lower.",
         "reproduces or amplifies human prejudice when training data or design choices reflect historical inequities",
         "Overflow error", "results from exceeding fixed integer bit width",
         "Lossy compression", "Phishing"),
        ("crowdsource", "crowdsourcing", 1400, "Citizen science / crowdsourcing",
         "Thousands of amateur astronomers classify galaxy shapes from telescope photos via a public web portal, accelerating research.",
         "harnesses large-scale public participation over the Internet to collect or analyze data",
         "Pair programming", "pairs two developers at one workstation",
         "DDoS attack", "Phishing"),
        ("creative-c", "ip-ethics", 1400, "Creative Commons license",
         "A photographer releases her images under a `CC BY-NC` license so teachers may reuse them freely with attribution for non-commercial lessons.",
         "lets creators grant specific public reuse permissions while retaining copyright",
         "Public domain", "removes all copyright restrictions entirely",
         "Trade secret", "Digital rights management"),
        ("open-src", "ip-ethics", 1400, "Open-source software",
         "Developers worldwide inspect, patch security flaws in, and redistribute the Linux kernel under a public license.",
         "makes source code publicly viewable, modifiable, and shareable to accelerate collaborative improvement",
         "Proprietary software", "keeps source code closed and restricts modification",
         "Phishing", "Keylogging"),
        ("phishing", "cybersecurity", 1400, "Phishing",
         "An employee receives an urgent email spoofed to look like the company's IT desk asking her to verify her password on a look-alike login page.",
         "uses social engineering and deceptive messages to trick victims into revealing credentials",
         "DDoS attack", "floods a server with traffic from compromised bots to deny service",
         "Keylogging", "Symmetric encryption"),
        ("ddos", "cybersecurity", 1450, "Distributed Denial of Service (DDoS)",
         "Thousands of malware-infected smart cameras simultaneously flood a retail website with fake requests, crashing the site for real shoppers.",
         "overwhelms a target server's bandwidth or CPU using coordinated traffic from many compromised devices",
         "Phishing", "tricks individual users into typing passwords on fake sites",
         "Rogue access point", "SQL injection"),
        ("keylogger", "cybersecurity", 1450, "Keylogging",
         "Malware silently installed via a trojan records every keystroke a victim types, capturing banking passwords and sending them to an attacker.",
         "secretly logs keyboard input to steal passwords and sensitive information",
         "Phishing", "relies on tricking users with fraudulent emails",
         "Firewall", "Multifactor authentication"),
        ("rogue-ap", "cybersecurity", 1450, "Rogue access point",
         "An attacker sets up a fake free Wi-Fi hotspot named `Airport_Free_WiFi` in a terminal to intercept unencrypted traffic from travelers.",
         "lures users onto an unauthorized wireless network to eavesdrop on or alter their data",
         "Certificate authority", "verifies the legitimate cryptographic identity of websites",
         "DDoS", "Spam"),
        ("sym-enc", "encryption", 1450, "Symmetric encryption",
         "Both sender and receiver use the exact same secret key to encrypt and decrypt a message quickly, requiring a secure way to share that key first.",
         "uses one shared secret key for both encryption and decryption",
         "Public-key (asymmetric) encryption", "uses a public key to encrypt and a mathematically linked private key to decrypt",
         "Hashing", "Lossless compression"),
        ("pub-key", "encryption", 1450, "Public-key (asymmetric) encryption",
         "A browser encrypts a session key using a bank's publicly posted key so that only the bank's secret private key can decrypt it.",
         "enables secure communication over open networks without pre-sharing a secret key",
         "Symmetric encryption", "requires both parties to possess the same secret key beforehand",
         "Phishing", "Steganography"),
        ("cert-auth", "encryption", 1450, "Certificate Authority (CA)",
         "A browser trusts that `bank.com`'s public key genuinely belongs to the bank because a trusted third-party organization digitally signed its certificate.",
         "issues digital certificates verifying ownership of public keys to prevent impersonation",
         "DNS server", "maps domain names to numeric IP addresses without proving cryptographic identity",
         "Firewall", "Proxy server"),
        ("mfa", "cybersecurity", 1400, "Multifactor authentication (MFA)",
         "Logging into an account requires both a password (something you know) and a one-time code from a hardware token (something you have).",
         "strengthens account security by requiring at least two independent categories of verification",
         "Single-factor password", "relies solely on a memorized secret that phishing can compromise",
         "Symmetric encryption", "Data mining"),
        ("pii", "privacy", 1400, "Personally Identifiable Information (PII)",
         "Combining a user's Social Security number, home address, and biometric fingerprint allows direct identification of an individual.",
         "encompasses data that can be used alone or combined to identify, locate, or impersonate a specific person",
         "Anonymized aggregate data", "summarizes group trends without identifying specific individuals",
         "Metadata", "Open-source code"),
        ("cookies", "privacy", 1400, "Browser cookies and tracking",
         "After viewing hiking boots on one store, a user sees ads for those exact boots across unrelated news websites.",
         "store small state/identifier files in a browser to maintain sessions or track cross-site browsing behavior",
         "Keylogging", "uses malware to record physical keystrokes",
         "DDoS", "Public-key encryption"),
        ("patch-upd", "cybersecurity", 1400, "Software security patching",
         "Shortly after a zero-day flaw is discovered in a web browser, the vendor pushes an automatic update closing the vulnerability.",
         "reduces exploit risk by fixing known software vulnerabilities before attackers can leverage them",
         "Phishing", "exploits human trust rather than code flaws",
         "Encryption", "Redundancy"),
        ("virus-worm", "cybersecurity", 1450, "Computer virus versus worm",
         "Malicious code embeds itself inside a shared spreadsheet macro and spreads only when users open the infected file.",
         "distinguishes a virus (needs a host file/user action) from a self-replicating network worm",
         "Firewall", "filters incoming and outgoing network traffic",
         "Certificate authority", "Multifactor authentication"),
        ("accessib", "digital-divide", 1400, "Computing accessibility",
         "Adding alt-text descriptions to images, closed captions to videos, and full keyboard navigation allows blind and deaf users to use a web app.",
         "designs hardware and software so people with diverse physical or cognitive abilities can participate fully",
         "Digital rights management", "restricts copying of copyrighted media",
         "Algorithmic bias", "Crowdsourcing"),
        ("unintended", "ip-ethics", 1400, "Unintended consequences of computing",
         "Location-sharing features designed to help friends meet up safely can also be misused for stalking if privacy defaults are too permissive.",
         "illustrates that beneficial computing innovations often introduce unforeseen privacy or safety risks",
         "Syntax error", "prevents a program from compiling",
         "Lossless compression", "Fault tolerance"),
        ("digital-sig", "encryption", 1450, "Digital signature",
         "A software vendor signs an installer with its private key so users can verify with the vendor's public key that the file was not tampered with.",
         "provides cryptographic proof of both sender authenticity and message integrity",
         "Plaintext checksum", "detects accidental corruption but cannot prevent deliberate forgery",
         "Phishing", "Cookie tracking"),
    ]
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in u5:
        qs.append(q(f"csp-u5-{slug}-app", 5, topic, elo, f"{scen}\n\nWhich AP CSP concept BEST applies here?", cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"csp-u5-{slug}-mech", 5, topic, min(1650, elo + 50), f"In AP CSP, what does **{cname}** describe?", f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It only occurs inside CPU registers"], f"{cname} {mech}."))
        qs.append(q(f"csp-u5-{slug}-diff", 5, topic, min(1650, elo + 100), f"How does **{contrast}** differ from **{cname}**?", f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} mean the exact same thing", f"{contrast} is a subtype of {d2}"], f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


def main() -> None:
    questions = build_unit1() + build_unit2() + build_unit3() + build_unit4() + build_unit5()
    validate_batch(questions, expected_count=300, expected_units=5, min_hard=290)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 verified, CED-aligned AP Computer Science Principles questions across all 5 units.",
        questions,
    )


if __name__ == "__main__":
    main()
