"""Audit all seeded EasyAP question SQL files for formatting, font, LaTeX, and plain_math errors."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from formatting import format_math_markdown
from ui_theme import plain_math

MIG_DIR = ROOT / "supabase" / "migrations"
SEED_FILES = [
    "20261213154500_fix_calc_ab_choices.sql",
    "20261213160500_seed_ap_physics_c_em_300.sql",
    "20261213161000_seed_ap_physics_c_mech_300.sql",
    "20261213162000_seed_ap_english_lang_300.sql",
    "20261213163000_seed_ap_us_history_300.sql",
    "20261213164000_seed_ap_precalculus_300.sql",
    "20261213165500_seed_ap_microeconomics_300.sql",
    "20261213170500_seed_ap_macroeconomics_300.sql",
    "20261213171500_seed_ap_psychology_300.sql",
    "20261213172500_seed_ap_us_gov_300.sql",
    "20261213173500_seed_ap_world_history_300.sql",
    "20261213174500_seed_ap_calc_bc_300.sql",
    "20261213175500_seed_ap_csa_300.sql",
    "20261213180500_seed_ap_csp_300.sql",
    "20261213181500_seed_ap_statistics_300.sql",
    "20261213182500_seed_ap_biology_300.sql",
    "20261213183500_seed_ap_chemistry_300.sql",
    "20261213184500_seed_ap_physics_1_300.sql",
    "20261213191000_seed_visual_questions_120.sql",
    "20261213192500_seed_visual_questions_200.sql",
    "20261213194000_seed_visual_questions_200_hi.sql",
]

ROW_START_RE = re.compile(r"^\s+\('([^']+)', '([^']+)', (\d+), '([^']+)', (\d+), '([^']+)', ")
RAW_SYMPY_RE = re.compile(r"\b(?:oo|zoo|nan)\b|Rational\(|exp\(|log\(")


def iter_sql_rows(text: str):
    """Yield (seed_key, course_slug, prompt, choices_json, expl) from multi-line VALUES tuples."""
    # Split on "), \n    ('" boundaries between rows
    q_start = text.find("INSERT INTO public.questions")
    if q_start == -1:
        return
    idx = text.find("VALUES\n", q_start)
    if idx == -1:
        return
    body = text[idx + len("VALUES\n"):]
    end = body.rfind("ON CONFLICT")
    if end != -1:
        body = body[:end]
    # Parse each SQL tuple cleanly using a small state machine for single-quoted strings
    i = 0
    n = len(body)
    while i < n:
        if body[i] != "(":
            i += 1
            continue
        i += 1
        fields: list[str | None] = []
        while i < n:
            while i < n and body[i] in " \t\r\n":
                i += 1
            if i >= n:
                break
            if body[i] == "'":
                i += 1
                buf = []
                while i < n:
                    if body[i] == "'" and i + 1 < n and body[i + 1] == "'":
                        buf.append("'")
                        i += 2
                    elif body[i] == "'":
                        i += 1
                        break
                    else:
                        buf.append(body[i])
                        i += 1
                # Skip optional ::jsonb cast
                if body[i:i + 7] == "::jsonb":
                    i += 7
                fields.append("".join(buf))
            else:
                start = i
                while i < n and body[i] not in ",)":
                    i += 1
                tok = body[start:i].strip()
                fields.append(None if tok == "NULL" else tok)
            while i < n and body[i] in " \t\r\n":
                i += 1
            if i < n and body[i] == ",":
                i += 1
                continue
            if i < n and body[i] == ")":
                i += 1
                break
        if len(fields) in (12, 13):
            yield fields[:12]


def audit() -> int:
    course_units: dict[str, set[int]] = {}
    course_re = re.compile(
        r"\('([^']+)',\s*'[^']+',\s*'[^']+',\s*'[^']+',\s*(?:TRUE|FALSE),\s*(?:TRUE|FALSE),\s*'(\{.*?\})'::jsonb\)"
    )
    for fn in ("20261211172108_easyap_wave1.sql", "20261213162000_seed_ap_english_lang_300.sql"):
        for cm in course_re.finditer((MIG_DIR / fn).read_text(encoding="utf-8")):
            course_units[cm.group(1)] = {int(k) for k in json.loads(cm.group(2))}

    issues: dict[str, list] = {
        "unknown_course_or_unit": [],
        "unbalanced_dollar": [],
        "choice_caret": [],
        "choice_underscore": [],
        "choice_star": [],
        "choice_brace": [],
        "choice_backslash": [],
        "takeaway_unbalanced": [],
        "takeaway_bad_split": [],
        "accidental_math_in_humanities": [],
        "raw_sympy_token": [],
        "prose_underscore_outside_math": [],
    }
    total = 0

    for fname in SEED_FILES:
        text = (MIG_DIR / fname).read_text(encoding="utf-8")
        for fields in iter_sql_rows(text):
            sk, slug, u_str, _topic, _elo, _qtype, prompt, cjson, _ans, _ajson, expl, _sv = fields
            total += 1
            if slug not in course_units or int(u_str or 0) not in course_units[slug]:
                issues["unknown_course_or_unit"].append((sk, slug, u_str))
            prompt = prompt or ""
            expl = expl or ""

            fp = format_math_markdown(prompt)
            fe = format_math_markdown(expl)
            if fp.count("$") % 2 != 0 or fe.count("$") % 2 != 0:
                issues["unbalanced_dollar"].append((sk, fp[:80]))

            for label, rendered in (("prompt", fp), ("expl", fe)):
                plain_parts = re.split(r"\$[^$]+\$|`[^`]+`", rendered)
                for seg in plain_parts:
                    if "_" in seg:
                        issues["prose_underscore_outside_math"].append((sk, label, seg[:80]))

            takeaway = re.split(
                r"(?<!\bNo\.)(?<!\bv\.)(?<!\bvs\.)(?<!\bCo\.)(?<!\bDr\.)(?<!\bJr\.)(?<!\bSt\.)(?<=[.!?])\s+",
                expl.strip(),
                maxsplit=1,
            )[0]
            ft = format_math_markdown(takeaway)
            if ft.count("$") % 2 != 0:
                issues["takeaway_unbalanced"].append((sk, takeaway[:80]))
            if len(takeaway) < 25 or takeaway.endswith(" v."):
                issues["takeaway_bad_split"].append((sk, takeaway))

            if slug in ("ap-english-lang", "ap-us-history"):
                if "$" in fp or "$" in fe:
                    issues["accidental_math_in_humanities"].append(
                        (sk, re.findall(r"\$[^$]+\$", fp + " " + fe)[:3])
                    )

            if cjson is not None:
                for ch in json.loads(cjson):
                    pm = plain_math(ch["text"])
                    if "^" in pm:
                        issues["choice_caret"].append((sk, ch["text"], pm))
                    if "_" in pm:
                        issues["choice_underscore"].append((sk, ch["text"], pm))
                    if "*" in pm:
                        issues["choice_star"].append((sk, ch["text"], pm))
                    if "{" in pm or "}" in pm:
                        issues["choice_brace"].append((sk, ch["text"], pm))
                    if "\\" in pm:
                        issues["choice_backslash"].append((sk, ch["text"], pm))
                    if RAW_SYMPY_RE.search(pm):
                        issues["raw_sympy_token"].append((sk, ch["text"], pm))

    print(f"Audited {total} questions")
    fail_count = 0
    for k, v in issues.items():
        if v:
            fail_count += len(v)
        print(f"  {k}: {len(v)}", v[:5] if v else "")
    return fail_count


if __name__ == "__main__":
    raise SystemExit(1 if audit() > 0 else 0)
