"""Shared SymPy formatting, MCQ/FRQ builders, validation, and SQL emitter for EasyAP seeds."""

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


def fmt_val(expr: sp.Expr | int | float) -> str:
    val = sp.simplify(sp.nsimplify(sp.sympify(expr), rational=True))
    return str(val).replace("**", "^").replace("log(", "ln(").replace("exp(", "e^(")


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
    course_slug: str,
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
        if not sympy_verified:
            return False
        return any(is_equivalent(cand, prev) for prev in seen_texts)

    for d in distractors:
        if d.strip() and not _is_dup(d):
            seen_texts.append(d)
            seen_pm.add(plain_math(d))
            clean_d.append(d)

    if len(clean_d) < 3:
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
        "course_slug": course_slug,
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
    course_slug: str,
    seed_key: str,
    unit: int,
    topic: str,
    elo: int,
    prompt: str,
    answer_expr: sp.Expr | int | float,
    explanation: str,
) -> dict:
    return {
        "seed_key": seed_key,
        "course_slug": course_slug,
        "unit_number": unit,
        "topic_tag": topic,
        "elo_rating": elo,
        "question_type": "frq_checkpoint",
        "prompt_md": prompt,
        "choices_json": None,
        "correct_answer": None,
        "accepted_answers_json": fmt_frq_accepted(answer_expr),
        "explanation_steps_md": explanation,
        "sympy_verified": True,
    }


def validate_batch(questions: list[dict], *, expected_count: int, expected_units: int, min_hard: int) -> None:
    assert len(questions) == expected_count, f"Expected {expected_count}, got {len(questions)}"
    seed_keys = [q["seed_key"] for q in questions]
    assert len(seed_keys) == len(set(seed_keys)), "Duplicate seed_key found!"
    prompts = [q["prompt_md"] for q in questions]
    if len(prompts) != len(set(prompts)):
        counts = Counter(prompts)
        dups = [(q["seed_key"], q["prompt_md"][:60]) for q in questions if counts[q["prompt_md"]] > 1]
        raise AssertionError(f"Duplicate prompt_md found: {dups[:4]}")

    units = Counter(q["unit_number"] for q in questions)
    assert set(units.keys()) == set(range(1, expected_units + 1)), f"Missing units: {units}"

    hard_count = sum(1 for q in questions if q["elo_rating"] >= 1350)
    assert hard_count >= min_hard, f"Expected >={min_hard} hard (Elo>=1350), got {hard_count}"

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
                assert choices[i]["text"] not in ("zoo", "nan", "oo", "-oo"), f"SymPy infinity/nan in {q['seed_key']}"
                if q["sympy_verified"]:
                    for j in range(i + 1, 4):
                        assert not is_equivalent(choices[i]["text"], choices[j]["text"]), (
                            f"Equivalent choices in {q['seed_key']}: {choices[i]['text']} vs {choices[j]['text']}"
                        )
            for r_txt in rendered:
                assert "\\" not in r_txt, f"Raw backslash in plain_math for {q['seed_key']}: {r_txt}"
            mcq_keys[q["correct_answer"]] += 1
        else:
            accepted = q["accepted_answers_json"]
            assert accepted and all(check_frq_answer(a, accepted) for a in accepted), f"FRQ fail: {q['seed_key']}"
            assert not check_frq_answer("999999.123", accepted), f"FRQ false positive: {q['seed_key']}"

    print(f"VALIDATED {len(questions)} questions")
    print(f"Units: {dict(sorted(units.items()))}")
    print(f"Hard (Elo>=1350): {hard_count}/{len(questions)} ({100*hard_count/len(questions):.1f}%)")
    print(f"MCQ key balance: {dict(sorted(mcq_keys.items()))}")
    print(f"Types: {dict(Counter(q['question_type'] for q in questions))}")


def _sql_str(val: str | None) -> str:
    if val is None:
        return "NULL"
    return "'" + val.replace("'", "''") + "'"


def write_seed_sql(out_path: Path, header: str, questions: list[dict]) -> None:
    lines = [
        f"-- {header}",
        "INSERT INTO public.questions",
        "    (seed_key, course_slug, unit_number, topic_tag, elo_rating, question_type,",
        "     prompt_md, choices_json, correct_answer, accepted_answers_json,",
        "     explanation_steps_md, sympy_verified)",
        "VALUES",
    ]
    rows = []
    for q in questions:
        c_json = f"{_sql_str(json.dumps(q['choices_json']))}::jsonb" if q["choices_json"] is not None else "NULL"
        a_json = f"{_sql_str(json.dumps(q['accepted_answers_json']))}::jsonb" if q["accepted_answers_json"] is not None else "NULL"
        sv = "TRUE" if q["sympy_verified"] else "FALSE"
        rows.append(
            f"    ({_sql_str(q['seed_key'])}, {_sql_str(q['course_slug'])}, {q['unit_number']}, "
            f"{_sql_str(q['topic_tag'])}, {q['elo_rating']}, {_sql_str(q['question_type'])}, "
            f"{_sql_str(q['prompt_md'])}, {c_json}, {_sql_str(q['correct_answer'])}, {a_json}, "
            f"{_sql_str(q['explanation_steps_md'])}, {sv})"
        )
    lines.append(",\n".join(rows))
    lines.append("ON CONFLICT (seed_key) DO NOTHING;")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(questions)} rows)")
