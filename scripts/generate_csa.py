"""Generate and verify 300 original AP Computer Science A (Java) questions across all 10 CED units."""

from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-csa"
OUT_SQL = SCRIPT_DIR.parent / "supabase" / "migrations" / "20261213175500_seed_ap_csa_300.sql"


def q(sk: str, u: int, topic: str, elo: int, prompt: str, ans: str, dists: list[str], expl: str) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


def java_div(a: int, b: int) -> int:
    return int(a / b)  # truncates toward zero like Java


# ---------------------------------------------------------------------------
# Unit 1: Primitive Types (30)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    qs: list[dict] = []
    # 1A. Integer division + modulo + casting precedence (30)
    cases = [
        (17, 5, 3, 1350), (23, 4, 2, 1350), (19, 6, 4, 1400), (29, 7, 3, 1400), (31, 8, 5, 1400),
        (14, 3, 2, 1350), (25, 6, 4, 1400), (37, 5, 3, 1400), (41, 9, 2, 1450), (13, 4, 5, 1400),
        (22, 7, 3, 1400), (35, 4, 6, 1450), (47, 6, 5, 1450), (53, 8, 3, 1450), (11, 3, 4, 1350),
    ]
    for i, (a, b, c, elo) in enumerate(cases, 1):
        val = java_div(a, b) + (a % b) * c
        prompt = f"In Java, what is the value of `int x = {a} / {b} + {a} % {b} * {c};`?"
        expl = (
            f"Java integer division truncates toward zero (`{a} / {b} = {java_div(a, b)}`), and `%` and `*` have equal precedence left-to-right (`{a} % {b} * {c} = {(a % b) * c}`). "
            f"Adding gives `{val}`."
        )
        qs.append(q(f"csa-u1-intdiv-{i:02d}", 1, "integer-division", elo, prompt, str(val),
                    [str((java_div(a, b) + a % b) * c), str(java_div(a, b) + a % (b * c)), str(val + 1)], expl))

        # Casting trap: (double)(a / b) vs (double) a / b
        trunc_d = float(java_div(a, b))
        real_d = round(a / b, 4)
        prompt2 = f"What is stored in `d` after executing `double d = (double) ({a} / {b});` in Java?"
        expl2 = (
            f"Parentheses force integer division `{a} / {b}` to evaluate first as `{java_div(a, b)}` before casting to `double`. "
            f"Thus `d` stores `{trunc_d}` rather than `{real_d}`."
        )
        qs.append(q(f"csa-u1-cast-{i:02d}", 1, "casting", elo + 50, prompt2, f"{trunc_d}",
                    [f"{real_d}", f"{a % b}.0", "Compile-time error"], expl2))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Using Objects (30)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    words = [
        ("COMPUTER", 2, 5), ("ALGORITHM", 1, 6), ("VARIABLE", 3, 7), ("INHERITANCE", 2, 7),
        ("POLYMORPHISM", 4, 9), ("ITERATION", 1, 5), ("RECURSION", 2, 6), ("BOOLEAN", 1, 4),
        ("INTERFACE", 3, 8), ("CONSTRUCTOR", 2, 6), ("PARAMETER", 4, 8), ("ENCAPSULATE", 2, 6),
        ("ARRAYLIST", 3, 7), ("EXCEPTION", 2, 6), ("SUBSTRING", 3, 8),
    ]
    for i, (w, s, e) in enumerate(words, 1):
        sub = w[s:e]
        prompt = f"In Java, if `String s = \"{w}\";`, what is returned by `s.substring({s}, {e})`?"
        expl = (
            f"`substring(start, end)` includes index `start` and excludes index `end` (0-indexed). "
            f"For `\"{w}\"`, indices `{s}` through `{e - 1}` produce `\"{sub}\"`."
        )
        qs.append(q(f"csa-u2-substr-{i:02d}", 2, "string-methods", 1350 + (i % 4) * 50, prompt, f'"{sub}"',
                    [f'"{w[s:e + 1]}"', f'"{w[s - 1:e]}"', f'"{w[s:e - 1]}"'], expl))

        # String concatenation order: a + b + "X" vs "X" + a + b
        a, b = i + 2, i + 5
        prompt2 = f"What is printed by `System.out.println({a} + {b} + \"=\" + {a} + {b});` in Java?"
        ans2 = f'"{a + b}={a}{b}"'
        expl2 = (
            f"Java evaluates `+` left-to-right: `{a} + {b}` performs integer addition (`{a + b}`), then `\"=\"` switches to String concatenation for the remaining operands. "
            f"Output is `{ans2}`."
        )
        qs.append(q(f"csa-u2-concat-{i:02d}", 2, "string-concat", 1450 + (i % 3) * 50, prompt2, ans2,
                    [f'"{a}{b}={a}{b}"', f'"{a + b}={a + b}"', f'"{a}{b}={a + b}"'], expl2))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Boolean Expressions and if Statements (30)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    qs: list[dict] = []
    # 3A. De Morgan's Laws (15)
    dm = [
        ("!(a < 5 && b >= 3)", "a >= 5 || b < 3", "a >= 5 && b < 3", "a > 5 || b <= 3", "a <= 5 || b > 3"),
        ("!(a == 0 || b != 4)", "a != 0 && b == 4", "a != 0 || b == 4", "a == 0 && b == 4", "a != 0 && b != 4"),
        ("!(x > 10 && y <= 2)", "x <= 10 || y > 2", "x < 10 || y >= 2", "x <= 10 && y > 2", "x > 10 || y > 2"),
        ("!(p || !q)", "!p && q", "!p || q", "!p && !q", "p && !q"),
        ("!(!a && b)", "a || !b", "a && !b", "!a || !b", "a || b"),
        ("!(n % 2 == 0 && n > 0)", "n % 2 != 0 || n <= 0", "n % 2 != 0 && n <= 0", "n % 2 != 0 || n < 0", "n % 2 == 0 || n <= 0"),
        ("!(x >= 1 || y < 9)", "x < 1 && y >= 9", "x <= 1 && y > 9", "x < 1 || y >= 9", "x > 1 && y >= 9"),
        ("!(a != b && c == 7)", "a == b || c != 7", "a == b && c != 7", "a != b || c != 7", "a == b || c == 7"),
        ("!(k <= 0 || k > 100)", "k > 0 && k <= 100", "k >= 0 && k < 100", "k > 0 || k <= 100", "k < 0 && k >= 100"),
        ("!(!x || !y)", "x && y", "x || y", "!x && !y", "!(x && y)"),
        ("!(m > 3 && m < 8)", "m <= 3 || m >= 8", "m < 3 || m > 8", "m <= 3 && m >= 8", "m >= 3 || m <= 8"),
        ("!(flag && count == 0)", "!flag || count != 0", "!flag && count != 0", "flag || count != 0", "!flag || count == 0"),
        ("!(r != 1 || s <= 4)", "r == 1 && s > 4", "r == 1 || s > 4", "r == 1 && s >= 4", "r != 1 && s > 4"),
        ("!(a < b && b < c)", "a >= b || b >= c", "a > b || b > c", "a >= b && b >= c", "a <= b || b <= c"),
        ("!(x == 5 || y >= 12)", "x != 5 && y < 12", "x != 5 || y < 12", "x != 5 && y <= 12", "x == 5 && y < 12"),
    ]
    for i, (orig, ans, d1, d2, d3) in enumerate(dm, 1):
        prompt = f"By De Morgan's Laws, which Java boolean expression is equivalent to `{orig}`?"
        expl = f"Distribute `!` by flipping `&&` to `||` (and vice versa) and negating each relational operator (`<` becomes `>=`, `==` becomes `!=`). This gives `{ans}`."
        qs.append(q(f"csa-u3-demorgan-{i:02d}", 3, "de-morgans-law", 1450 + (i % 4) * 50,
                    prompt, f"`{ans}`", [f"`{d1}`", f"`{d2}`", f"`{d3}`"], expl))

    # 3B. Short-circuit evaluation & compound if-else tracing (15)
    for i, (x0, y0) in enumerate([
        (0, 10), (0, 5), (2, 10), (3, 12), (4, 8), (5, 15), (0, 20), (6, 18),
        (2, 7), (3, 5), (0, 12), (4, 16), (5, 10), (0, 8), (7, 14),
    ], 1):
        safe = (x0 != 0) and ((y0 // x0) > 2)
        ans = "true" if safe else "false"
        prompt = f"Given `int x = {x0}; int y = {y0};`, what is the result of evaluating `(x != 0) && (y / x > 2)` in Java?"
        expl = (
            f"Because `&&` short-circuits, when `x == 0` the left operand is `false` and `y / x` is never evaluated (avoiding `ArithmeticException`). "
            f"For `x = {x0}, y = {y0}`, the expression evaluates to `{ans}`."
        )
        qs.append(q(f"csa-u3-shortcirc-{i:02d}", 3, "short-circuit", 1450 + (i % 4) * 50,
                    prompt, f"`{ans}`", [f"`{'false' if safe else 'true'}`", "Throws ArithmeticException", "Compile-time error"], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Iteration (30)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    qs: list[dict] = []
    # 4A. Triangular nested loop iteration counts (15)
    for i, n in enumerate([4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20], 1):
        count = sum(1 for r in range(n) for c in range(r + 1, n))
        prompt = (
            f"How many times does `count++` execute in the following Java loop?\n\n"
            f"`for (int i = 0; i < {n}; i++) {{ for (int j = i + 1; j < {n}; j++) {{ count++; }} }}`"
        )
        expl = f"The inner loop runs `({n} - 1) + ({n} - 2) + ... + 1 = {n}({n - 1})/2 = {count}` times."
        qs.append(q(f"csa-u4-nested-{i:02d}", 4, "nested-loops", 1450 + (i % 4) * 50,
                    prompt, str(count), [str(n * n), str(n * (n + 1) // 2), str(count - n)], expl))

    # 4B. While loop digit sum / halving trace (15)
    nums = [1234, 2468, 3579, 4096, 5123, 6204, 7182, 8341, 9052, 13579, 24680, 31415, 42019, 55512, 67890]
    for i, num in enumerate(nums, 1):
        dsum = sum(int(ch) for ch in str(num))
        prompt = (
            f"What is the value of `s` after this Java loop finishes?\n\n"
            f"`int n = {num}, s = 0; while (n > 0) {{ s += n % 10; n /= 10; }}`"
        )
        expl = f"Each iteration extracts the last digit with `n % 10` and drops it with `n /= 10`, summing all digits of `{num}` to `{dsum}`."
        qs.append(q(f"csa-u4-while-{i:02d}", 4, "while-loops", 1400 + (i % 4) * 50,
                    prompt, str(dsum), [str(len(str(num))), str(dsum + 1), str(num % 10)], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Writing Classes (30)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    # 5A. Static variable shared across instances (15)
    for i, (k, inc) in enumerate([(2, 1), (3, 2), (4, 1), (5, 2), (3, 3), (6, 1), (4, 3), (5, 3), (7, 2), (4, 4), (6, 2), (8, 1), (5, 4), (9, 2), (10, 3)], 1):
        ans = k * inc
        prompt = (
            f"Class `Counter` has `private static int total = 0;` and a constructor that executes `total += {inc};`. "
            f"If a program creates `{k}` separate `Counter` objects, what is `total`?"
        )
        expl = f"A `static` field belongs to the class and is shared across all instances. Creating `{k}` objects adds `{inc}` each time, giving `{ans}`."
        qs.append(q(f"csa-u5-static-{i:02d}", 5, "static-variables", 1400 + (i % 4) * 50,
                    prompt, str(ans), [str(inc), "0", str(k)], expl))

    # 5B. Pass-by-value of primitives vs object references (15)
    for i, (a0, add) in enumerate([(5, 3), (8, 4), (10, 5), (12, 6), (7, 2), (15, 5), (20, 4), (9, 7), (14, 3), (6, 8), (11, 9), (18, 2), (25, 5), (30, 6), (40, 10)], 1):
        prompt = (
            f"Method `void bump(int x) {{ x += {add}; }}` is called from `main` with `int n = {a0}; bump(n); System.out.print(n);`. "
            f"What is printed?"
        )
        expl = f"Java passes primitive arguments by value, copying `{a0}` into parameter `x`. Modifying `x` inside `bump` leaves `n` unchanged at `{a0}`."
        qs.append(q(f"csa-u5-passval-{i:02d}", 5, "pass-by-value", 1400 + (i % 4) * 50,
                    prompt, str(a0), [str(a0 + add), str(add), "Compile-time error"], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 6: Array (30)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    qs: list[dict] = []
    # 6A. Enhanced for-each loop cannot mutate primitive array elements (15)
    for i, a0 in enumerate([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16], 1):
        prompt = (
            f"What is `arr[0]` after executing:\n\n"
            f"`int[] arr = {{{a0}, {a0 + 2}, {a0 + 4}}}; for (int v : arr) {{ v *= 2; }}`"
        )
        expl = f"An enhanced `for-each` loop copies each element into local variable `v`. Reassigning `v *= 2` does not modify `arr`, so `arr[0]` stays `{a0}`."
        qs.append(q(f"csa-u6-foreach-{i:02d}", 6, "enhanced-for-loop", 1450 + (i % 4) * 50,
                    prompt, str(a0), [str(a0 * 2), str(a0 + 2), "ArrayIndexOutOfBoundsException"], expl))

    # 6B. Array shift-left / mystery sum trace (15)
    for i, base in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], 1):
        arr = [base, base + 2, base + 5, base + 9]
        for k in range(len(arr) - 1):
            arr[k] = arr[k + 1]
        ans = sum(arr)
        prompt = (
            f"Given `int[] a = {{{base}, {base + 2}, {base + 5}, {base + 9}}};`, we run "
            f"`for (int i = 0; i < a.length - 1; i++) {{ a[i] = a[i + 1]; }}`. What is the sum of all elements in `a` afterward?"
        )
        expl = f"Shifting left overwrites `a[0..2]` with `a[1..3]` while leaving `a[3]` duplicated at `{base + 9}`. The new array sums to `{ans}`."
        qs.append(q(f"csa-u6-shift-{i:02d}", 6, "array-algorithms", 1500 + (i % 3) * 50,
                    prompt, str(ans), [str(base + (base + 2) + (base + 5) + (base + 9)), str(ans - (base + 9)), str(ans + base)], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 7: ArrayList (30)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []
    # 7A. ArrayList.remove(i) forward-loop index-shift trap! (15: classic AP CSA hardest!)
    lists = [
        [2, 2, 3, 4], [5, 5, 5, 2], [4, 4, 1, 4], [3, 3, 6, 3], [7, 7, 7, 7],
        [1, 2, 2, 2], [6, 6, 2, 6], [8, 8, 8, 1], [9, 9, 3, 9], [2, 2, 2, 5],
        [4, 4, 4, 4, 1], [3, 3, 3, 2, 3], [5, 5, 1, 5, 5], [6, 6, 6, 6, 6], [2, 2, 7, 2, 2],
    ]
    for i, orig in enumerate(lists, 1):
        target = orig[0] if orig.count(orig[0]) >= 2 else orig[1]
        # Simulate buggy forward loop: for (int i=0; i<list.size(); i++) if (list.get(i)==target) list.remove(i);
        arr = list(orig)
        idx = 0
        while idx < len(arr):
            if arr[idx] == target:
                arr.pop(idx)
            idx += 1
        prompt = (
            f"An `ArrayList<Integer> list` initially holds `{orig}`. What does `list` contain after running:\n\n"
            f"`for (int i = 0; i < list.size(); i++) {{ if (list.get(i) == {target}) list.remove(i); }}`"
        )
        expl = (
            f"Removing index `i` shifts subsequent elements left while `i++` still advances, skipping consecutive occurrences of `{target}`. "
            f"The resulting list is `{arr}`."
        )
        fully_removed = [v for v in orig if v != target]
        qs.append(q(f"csa-u7-remove-{i:02d}", 7, "arraylist-remove-trap", 1550 + (i % 3) * 50,
                    prompt, f"`{arr}`", [f"`{fully_removed}`", f"`{orig}`", "IndexOutOfBoundsException"], expl))

    # 7B. Binary search max comparisons floor(log2(n)) + 1 (15)
    ns = [8, 15, 16, 31, 32, 63, 64, 100, 127, 128, 255, 256, 500, 1000, 1024]
    for i, n in enumerate(ns, 1):
        max_c = math.floor(math.log2(n)) + 1
        prompt = f"What is the maximum number of elements examined by binary search on a sorted `ArrayList` of `{n}` integers?"
        expl = f"Binary search halves the remaining interval each step, requiring at most $\\lfloor \\log_2({n}) \\rfloor + 1 = {max_c}$ comparisons."
        qs.append(q(f"csa-u7-binsearch-{i:02d}", 7, "searching-sorting", 1450 + (i % 4) * 50,
                    prompt, str(max_c), [str(n), str(n // 2), str(max_c - 1)], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 8: 2D Array (30)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []
    # 8A. 2D array trace: diagonal / column-major sum (30)
    for i in range(1, 16):
        g = [[i, i + 1, i + 2], [i + 3, i + 4, i + 5], [i + 6, i + 7, i + 8]]
        diag = g[0][0] + g[1][1] + g[2][2]
        prompt = (
            f"Given `int[][] m = {{{{{g[0][0]}, {g[0][1]}, {g[0][2]}}}, {{{g[1][0]}, {g[1][1]}, {g[1][2]}}}, {{{g[2][0]}, {g[2][1]}, {g[2][2]}}}}};`, "
            f"what is the sum of the main diagonal `m[k][k]` for `k = 0..2`?"
        )
        expl = f"The main diagonal elements are `m[0][0] = {g[0][0]}`, `m[1][1] = {g[1][1]}`, and `m[2][2] = {g[2][2]}`, summing to `{diag}`."
        qs.append(q(f"csa-u8-diag-{i:02d}", 8, "2d-arrays", 1400 + (i % 4) * 50,
                    prompt, str(diag), [str(sum(g[0])), str(sum(g[2])), str(diag + 3)], expl))

        # Dimensions: rows vs cols
        rows, cols = i + 2, i + 5
        prompt2 = f"For `int[][] grid = new int[{rows}][{cols}];`, what is `grid.length + grid[0].length`?"
        expl2 = f"`grid.length` is the number of rows (`{rows}`) and `grid[0].length` is the number of columns (`{cols}`), summing to `{rows + cols}`."
        qs.append(q(f"csa-u8-dims-{i:02d}", 8, "2d-arrays", 1350 + (i % 4) * 50,
                    prompt2, str(rows + cols), [str(rows * cols), str(rows), str(cols)], expl2))
    return qs


# ---------------------------------------------------------------------------
# Unit 9: Inheritance & Polymorphism (30)
# ---------------------------------------------------------------------------
def build_unit9() -> list[dict]:
    qs: list[dict] = []
    # 9A. Dynamic dispatch: Parent ref = new Child() calls Child's overridden method (15)
    for i, (pv, cv) in enumerate([
        (10, 20), (5, 15), (3, 9), (7, 14), (4, 12), (8, 24), (6, 18), (11, 22),
        (9, 27), (12, 36), (15, 30), (2, 8), (13, 26), (14, 28), (16, 32),
    ], 1):
        ans = cv + pv
        prompt = (
            f"Class `Base` defines `int f() {{ return {pv}; }}` and `int g() {{ return f() + {pv}; }}`. "
            f"Subclass `Sub extends Base` overrides `int f() {{ return {cv}; }}`. "
            f"What is returned by `Base b = new Sub(); b.g();`?"
        )
        expl = (
            f"Dynamic dispatch invokes `Sub.f()` (`{cv}`) even when called from inherited `Base.g()` through a `Base` reference. "
            f"Thus `b.g()` returns `{cv} + {pv} = {ans}`."
        )
        qs.append(q(f"csa-u9-poly-{i:02d}", 9, "polymorphism", 1550 + (i % 3) * 50,
                    prompt, str(ans), [str(pv + pv), str(cv), "Compile-time error"], expl))

    # 9B. Compile-time type vs runtime type validity (15)
    pairs = [
        ("Animal", "Dog", "bark()"), ("Vehicle", "Car", "honk()"), ("Shape", "Circle", "getRadius()"),
        ("Book", "AudioBook", "play()"), ("Employee", "Manager", "approveBudget()"), ("Account", "SavingsAccount", "addInterest()"),
        ("Device", "Phone", "dial()"), ("Instrument", "Guitar", "strum()"), ("Plant", "Tree", "shedLeaves()"),
        ("User", "Admin", "resetServer()"), ("Ticket", "StudentTicket", "getId()"), ("Item", "Perishable", "getExpiry()"),
        ("Person", "Athlete", "sprint()"), ("Polygon", "Square", "getSide()"), ("Media", "Podcast", "subscribe()"),
    ]
    for i, (sup, sub, meth) in enumerate(pairs, 1):
        prompt = (
            f"`{sub} extends {sup}` and defines a new method `{meth}` that does not exist in `{sup}`. "
            f"What happens when compiling `{sup} obj = new {sub}(); obj.{meth};`?"
        )
        expl = f"The Java compiler checks method existence against the declared compile-time type (`{sup}`), not the runtime type (`{sub}`). Because `{sup}` lacks `{meth}`, compilation fails."
        qs.append(q(f"csa-u9-compile-{i:02d}", 9, "inheritance-types", 1500 + (i % 3) * 50,
                    prompt, "Compile-time error",
                    [f"Calls {sub}.{meth} normally", "Throws NullPointerException at runtime", "Throws ClassCastException at runtime"], expl))
    return qs


# ---------------------------------------------------------------------------
# Unit 10: Recursion (30)
# ---------------------------------------------------------------------------
def build_unit10() -> list[dict]:
    qs: list[dict] = []
    # 10A. Numeric recursion trace f(n) = a * f(n - b) + c (30)
    rec_cases = [
        (2, 1, 1, 4, 1450), (2, 1, 3, 4, 1500), (3, 1, 1, 3, 1450), (2, 2, 3, 6, 1500),
        (2, 2, 1, 8, 1500), (3, 2, 2, 6, 1550), (1, 1, 4, 5, 1400), (2, 1, -1, 5, 1500),
        (3, 1, 2, 3, 1500), (2, 3, 4, 9, 1550), (2, 2, 5, 6, 1500), (3, 2, 1, 4, 1500),
        (2, 1, 2, 5, 1500), (4, 2, 1, 4, 1550), (2, 3, 2, 9, 1550),
        (2, 1, 0, 5, 1400), (3, 2, 0, 6, 1450), (2, 2, 2, 8, 1550), (3, 1, -1, 4, 1550),
        (2, 1, 4, 4, 1500), (2, 3, 1, 6, 1500), (3, 2, 3, 4, 1550), (2, 2, -1, 6, 1550),
        (4, 3, 2, 6, 1550), (2, 1, 5, 3, 1450), (3, 1, 0, 4, 1450), (2, 2, 4, 6, 1500),
        (2, 3, 3, 6, 1500), (3, 2, -2, 6, 1600), (2, 1, 3, 5, 1550),
    ]
    for i, (a, b, c, n0, elo) in enumerate(rec_cases, 1):
        def f(n: int) -> int:
            if n <= 0:
                return 1
            return a * f(n - b) + c

        ans = f(n0)
        prompt = (
            f"Consider the recursive Java method:\n\n"
            f"`int f(int n) {{ if (n <= 0) return 1; return {a} * f(n - {b}) + ({c}); }}`\n\n"
            f"What is returned by `f({n0})`?"
        )
        expl = f"Unwind the recursive calls down to base case `f(n <= 0) = 1`, then substitute back up. Evaluating `f({n0})` yields `{ans}`."
        qs.append(q(f"csa-u10-rec-{i:02d}", 10, "recursion-tracing", elo, prompt, str(ans),
                    [str(f(n0 - b)), str(ans + c if c != 0 else ans * 2), str(ans - 1)], expl))
    return qs


def main() -> None:
    questions = (
        build_unit1() + build_unit2() + build_unit3() + build_unit4() + build_unit5()
        + build_unit6() + build_unit7() + build_unit8() + build_unit9() + build_unit10()
    )
    validate_batch(questions, expected_count=300, expected_units=10, min_hard=290)
    write_seed_sql(
        OUT_SQL,
        "Seed 300 verified, CED-aligned AP Computer Science A (Java) questions across all 10 units.",
        questions,
    )


if __name__ == "__main__":
    main()
