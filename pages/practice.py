"""EasyAP adaptive practice runner with MCQ and SymPy-verified FRQ checks."""

from __future__ import annotations

import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scoring import (
    DEFAULT_RATING,
    check_frq_answer,
    mcq_is_correct,
    select_adaptive_question,
)
from supabase_client import current_user, current_user_id, get_db

_FORMULA_SHEET = """
**Mechanics**
- $F_{net} = ma$
- $K = \\frac{1}{2}mv^2$
- $p = mv$
- $W = \\Delta K$

**Electricity and Magnetism**
- $F = k\\frac{q_1q_2}{r^2}$
- $E = k\\frac{q}{r^2}$
- $V = IR$
- $P = I^2R$

**Chemistry**
- $n = \\frac{m}{M}$
- $pH = -\\log[H^+]$
- $Q = mc\\Delta T$
"""


def _load_questions(db, course_slug: str, unit_number: int | None) -> list[dict]:
    return db.list_questions(course_slug, unit_number)


def _unit_labels(course: dict) -> dict[str, int | None]:
    unit_titles = course.get("unit_titles") or {}
    if isinstance(unit_titles, list):
        unit_titles = {str(index + 1): title for index, title in enumerate(unit_titles)}

    labels: dict[str, int | None] = {"All units": None}
    numbers: list[int] = []
    for key in unit_titles:
        try:
            numbers.append(int(key))
        except (TypeError, ValueError):
            continue
    if not numbers:
        return labels
    for number in sorted(set(numbers)):
        title = unit_titles.get(str(number), "Unit summary")
        labels[f"Unit {number}: {title}"] = number
    return labels


def _choices(question: dict) -> dict[str, str]:
    raw_choices = question.get("choices_json") or []
    return {
        str(choice.get("key")): str(choice.get("text"))
        for choice in raw_choices
        if isinstance(choice, dict) and choice.get("key")
    }


def _correct_answer_text(question: dict, choices: dict[str, str], is_frq: bool) -> str:
    if is_frq:
        accepted = question.get("accepted_answers_json") or []
        return ", ".join(str(answer) for answer in accepted[:3]) or "See the explanation."
    key = str(question.get("correct_answer") or "")
    return f"{key}. {choices.get(key, '')}".strip()


def _sync_practice_state(filter_key: tuple[str, int | None]) -> dict:
    state = st.session_state.get("practice_state")
    if not isinstance(state, dict):
        state = {}
    if state.get("filter_key") != filter_key:
        state.clear()
        state.update(
            {
                "filter_key": filter_key,
                "seen_ids": [],
                "question_id": None,
                "shown_at": None,
                "submitted": False,
                "is_correct": None,
            }
        )
    st.session_state["practice_state"] = state
    return state


def _render_tools(course: dict, progress: dict) -> None:
    st.markdown("### Session")
    rating, attempts, streak = st.columns(3)
    rating.metric("Rating", f"{float(progress.get('rating') or 0):.0f}")
    attempts.metric("Attempts", int(progress.get("attempts_count") or 0))
    streak.metric("Streak", int(progress.get("current_streak") or 0))

    if course.get("has_desmos"):
        st.link_button(
            "Open Desmos",
            "https://www.desmos.com/calculator",
            use_container_width=True,
        )
    if course.get("has_formula_sheet"):
        with st.expander("Formula sheet", expanded=False):
            st.markdown(_FORMULA_SHEET)


def main() -> None:
    user = current_user()
    user_id = current_user_id()
    if not user or not user_id:
        st.warning("Sign in to start practice.")
        st.stop()

    db = get_db()
    if db is None:
        st.error("Supabase is not configured.")
        st.stop()

    try:
        courses = db.list_courses()
    except Exception:  # noqa: BLE001
        st.error("Could not load courses. Refresh the page and try again.")
        st.stop()

    if not courses:
        st.warning("No courses found. Run seed.sql against the Supabase project first.")
        st.stop()

    course_by_slug = {course["slug"]: course for course in courses}
    course_slugs = list(course_by_slug)
    saved = st.session_state.get("selected_course_slug")
    if saved not in course_by_slug:
        saved = course_slugs[0]
        st.session_state["selected_course_slug"] = saved

    selected_slug = st.selectbox(
        "Course",
        options=course_slugs,
        format_func=lambda slug: course_by_slug[slug]["title"],
        key="selected_course_slug",
    )
    course = course_by_slug[selected_slug]

    unit_labels = _unit_labels(course)
    selected_unit_label = st.selectbox(
        "Unit",
        options=list(unit_labels),
        key=f"practice_unit_{selected_slug}",
    )
    unit_number = unit_labels[selected_unit_label]

    try:
        questions = _load_questions(db, selected_slug, unit_number)
        progress = db.get_course_progress(user_id, selected_slug)
    except Exception:  # noqa: BLE001
        st.error("Could not load practice data. Refresh the page and try again.")
        st.stop()

    if not questions:
        st.info("No active questions match this filter. Choose another unit or run seed.sql.")
        st.stop()

    state = _sync_practice_state((selected_slug, unit_number))
    question_by_id = {str(question["id"]): question for question in questions}
    question_id = state.get("question_id")

    if question_id not in question_by_id:
        next_question = select_adaptive_question(
            questions,
            float(progress.get("rating") or DEFAULT_RATING),
            set(state.get("seen_ids") or []),
        )
        if next_question is None:
            st.info("No questions available for this filter.")
            st.stop()
        question_id = str(next_question["id"])
        state.update(
            {
                "question_id": question_id,
                "shown_at": time.time(),
                "submitted": False,
                "is_correct": None,
            }
        )
        st.session_state["practice_state"] = state

    question = question_by_id[question_id]
    if state.get("shown_at") is None:
        state["shown_at"] = time.time()
        st.session_state["practice_state"] = state

    is_frq = question.get("question_type") == "frq_checkpoint"
    choices = _choices(question)
    submitted = bool(state.get("submitted"))

    question_col, tools_col = st.columns([0.72, 0.28], gap="large")
    with question_col:
        st.caption(
            f"Unit {question.get('unit_number')} | {question.get('topic_tag', 'practice')} | "
            f"{'Free response' if is_frq else 'Multiple choice'} | "
            f"{len(questions)} questions in filter"
        )
        st.markdown(question.get("prompt_md") or "Question prompt unavailable.")
        st.write("")

        if is_frq:
            response = st.text_area(
                "Your answer",
                key=f"frq_answer_{question_id}",
                disabled=submitted,
                placeholder="Enter an exact value or expression, for example 3/2",
            )
        else:
            response = st.radio(
                "Choose one answer",
                options=list(choices),
                format_func=lambda key: f"{key}. {choices[key]}",
                index=None,
                key=f"mcq_answer_{question_id}",
                disabled=submitted,
            )

        if not submitted:
            if st.button(
                "Submit answer",
                type="primary",
                key=f"submit_{question_id}",
                use_container_width=True,
            ):
                clean_response = "" if response is None else str(response).strip()
                if not clean_response:
                    st.warning("Choose an answer first." if not is_frq else "Enter an answer first.")
                else:
                    is_correct = (
                        check_frq_answer(
                            clean_response,
                            question.get("accepted_answers_json") or [],
                        )
                        if is_frq
                        else mcq_is_correct(clean_response, question.get("correct_answer"))
                    )
                    elapsed = time.time() - float(state.get("shown_at") or time.time())
                    try:
                        db.record_attempt(
                            user_id,
                            question,
                            clean_response,
                            is_correct,
                            elapsed,
                        )
                    except Exception:  # noqa: BLE001
                        st.error("Could not log that attempt. Check the connection and try again.")
                    else:
                        state.update(
                            {
                                "submitted": True,
                                "is_correct": is_correct,
                                "response": clean_response,
                            }
                        )
                        st.rerun()
        else:
            if state.get("is_correct"):
                st.markdown('<div class="ap-correct">Correct.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="ap-wrong">Not quite.</div>', unsafe_allow_html=True)
                st.markdown(
                    f"**Correct answer:** {_correct_answer_text(question, choices, is_frq)}"
                )

            with st.expander("Step-by-step explanation", expanded=True):
                st.markdown(
                    question.get("explanation_steps_md") or "No explanation available."
                )

            if st.button(
                "Next question",
                type="primary",
                key=f"next_{question_id}",
                use_container_width=True,
            ):
                seen = set(state.get("seen_ids") or [])
                seen.add(question_id)
                if len(seen) >= len(questions):
                    seen = {question_id}
                state.update(
                    {
                        "question_id": None,
                        "shown_at": None,
                        "submitted": False,
                        "is_correct": None,
                        "seen_ids": sorted(seen),
                    }
                )
                st.session_state["practice_state"] = state
                st.rerun()

    with tools_col:
        _render_tools(course, progress)


main()
