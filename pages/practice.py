"""EasyAP adaptive practice runner with MCQ and SymPy-verified FRQ checks."""

from __future__ import annotations

import random
import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from formula_sheets import get_formula_sheet
from scoring import (
    accuracy_from_progress,
    check_frq_answer,
    mcq_is_correct,
    select_adaptive_question,
    target_rating_for_accuracy,
)
from supabase_client import (
    cached_courses,
    cached_mastered_ids,
    cached_questions,
    current_user,
    current_user_id,
    get_db,
)
from ui_theme import (
    answer_feedback,
    course_unit_labels,
    floating_desmos,
    hint,
    hud,
    plain_math,
    question_workspace,
    render_explanation,
    topbar,
)

_DESMOS_URL = "https://www.desmos.com/calculator"


def _unit_filter_options(course: dict) -> dict[str, int | None]:
    labels: dict[str, int | None] = {"All units": None}
    for number, label in course_unit_labels(course).items():
        labels[label] = number
    return labels


def _choices(question: dict) -> list[dict]:
    raw_choices = question.get("choices_json") or []
    return [
        {"key": str(choice.get("key")), "text": str(choice.get("text") or "")}
        for choice in raw_choices
        if isinstance(choice, dict) and choice.get("key")
    ]


def _correct_answer_text(question: dict, choices: dict[str, str], is_frq: bool) -> str:
    if is_frq:
        accepted = question.get("accepted_answers_json") or []
        formatted = [plain_math(answer) for answer in accepted[:3]]
        return ", ".join(formatted) or "see the explanation"
    key = str(question.get("correct_answer") or "")
    return f"{key}. {plain_math(choices.get(key, ''))}".strip()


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
                "elapsed": 0,
            }
        )
    st.session_state["practice_state"] = state
    return state


def _render_tools(course: dict) -> None:
    has_desmos = bool(course.get("has_desmos"))
    sheet_md = get_formula_sheet(course.get("slug"))
    has_sheet = bool(course.get("has_formula_sheet")) and bool(sheet_md)
    if not has_desmos and not has_sheet:
        floating_desmos(False, _DESMOS_URL)
        return
    columns = st.columns(2 if has_desmos and has_sheet else 1)
    if has_desmos:
        with columns[0]:
            show_desmos = st.toggle(
                "Desmos Graphing Calculator",
                key="show_desmos",
                help="Opens a movable, resizable Desmos window inside EasyAP.",
            )
            floating_desmos(bool(show_desmos), _DESMOS_URL)
    else:
        floating_desmos(False, _DESMOS_URL)
    if has_sheet:
        with columns[-1]:
            with st.expander("Formula sheet", expanded=False):
                st.markdown(sheet_md)


def _hint_text(is_math: bool) -> str:
    if is_math:
        return (
            "Tip: graph both sides of the equation in Desmos, or substitute the "
            "answer choices to see which one satisfies the condition."
        )
    return (
        "Tip: hover any choice and click ⊘ to eliminate options that contradict "
        "the question being asked."
    )


def _advance_question(state: dict, question_id: str, total: int) -> None:
    seen = set(state.get("seen_ids") or [])
    seen.add(question_id)
    if len(seen) >= total:
        seen = {question_id}
    state.update(
        {
            "question_id": None,
            "shown_at": None,
            "submitted": False,
            "is_correct": None,
            "elapsed": 0,
            "seen_ids": sorted(seen),
        }
    )
    st.session_state["practice_state"] = state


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
        courses = cached_courses(db)
    except Exception:  # noqa: BLE001
        st.error("Could not load courses. Refresh the page and try again.")
        st.stop()

    if not courses:
        st.warning("No courses found. Run seed.sql against the Supabase project first.")
        st.stop()

    topbar("practice", "Practice")

    course_by_slug = {course["slug"]: course for course in courses}
    course_slugs = list(course_by_slug)
    saved = st.session_state.get("selected_course_slug")
    if saved not in course_by_slug:
        saved = course_slugs[0]
        st.session_state["selected_course_slug"] = saved

    filter_col, unit_col = st.columns(2)
    with filter_col:
        selected_slug = st.selectbox(
            "Course",
            options=course_slugs,
            index=course_slugs.index(saved),
            format_func=lambda slug: course_by_slug[slug]["title"],
            key="_practice_course_picker",
        )
        st.session_state["selected_course_slug"] = selected_slug
    course = course_by_slug[selected_slug]

    unit_labels = _unit_filter_options(course)
    unit_options = list(unit_labels)
    pending = st.session_state.pop("_pending_practice_unit", None)
    if (
        isinstance(pending, tuple)
        and len(pending) == 2
        and pending[0] == selected_slug
        and pending[1] in unit_labels
    ):
        st.session_state[f"_practice_unit_{selected_slug}"] = pending[1]
    with unit_col:
        selected_unit_label = st.selectbox(
            "Unit",
            options=unit_options,
            key=f"_practice_unit_{selected_slug}",
        )
    unit_number = unit_labels[selected_unit_label]

    try:
        questions = cached_questions(db, selected_slug, unit_number)
        progress = db.get_course_progress(user_id, selected_slug)
        mastered_ids = cached_mastered_ids(db, user_id, selected_slug)
    except Exception:  # noqa: BLE001
        st.error("Could not load practice data. Refresh the page and try again.")
        st.stop()

    if not questions:
        st.info("No active questions match this filter. Choose another unit or run seed.sql.")
        st.stop()

    visual_questions = [q for q in questions if q.get("image_url")]
    diagrams_only = bool(
        visual_questions
        and st.toggle(f"Diagrams only ({len(visual_questions)})", key=f"_diagrams_only_{selected_slug}")
    )
    if diagrams_only:
        questions = visual_questions

    state = _sync_practice_state((selected_slug, unit_number, diagrams_only))
    question_by_id = {str(question["id"]): question for question in questions}
    question_id = state.get("question_id")

    if question_id not in question_by_id:
        accuracy_pct = accuracy_from_progress(progress)
        target_rating = target_rating_for_accuracy(
            accuracy_pct,
            int(progress.get("attempts_count") or 0),
        )
        shuffle_seed = st.session_state.setdefault(
            "_practice_shuffle_seed",
            random.SystemRandom().randrange(1 << 30),
        )
        next_question = select_adaptive_question(
            questions,
            target_rating,
            set(state.get("seen_ids") or []),
            mastered_ids=mastered_ids,
            seed=shuffle_seed,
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
    choice_text = {choice["key"]: choice["text"] for choice in choices}
    submitted = bool(state.get("submitted"))

    right_badges = [
        f"Accuracy {accuracy_from_progress(progress):.0f}%",
        f"Streak {int(progress.get('current_streak') or 0)}",
    ]
    accent = None
    if submitted:
        accent = (
            f"Unit {question.get('unit_number')} · {question.get('topic_tag', 'practice')} · "
            f"Elo {question.get('elo_rating', 'n/a')}"
        )
    hud(
        left=[
            selected_unit_label if unit_number is not None else "All units",
            f"Question #{len(state.get('seen_ids') or []) + 1}",
        ],
        right=right_badges + ([f"{state.get('elapsed', 0)}s"] if submitted else []),
        accent=accent,
    )
    _render_tools(course)

    submit_clicked = False
    next_clicked = False

    def _render_footer() -> None:
        nonlocal submit_clicked, next_clicked
        if not submitted:
            if st.button(
                "Submit Answer",
                type="primary",
                key=f"submit_{question_id}",
                use_container_width=True,
            ):
                submit_clicked = True
            hint(_hint_text(bool(course.get("has_desmos"))))
            return

        answer_feedback(
            is_correct=bool(state.get("is_correct")),
            selected_answer=str(state.get("response") or ""),
            correct_answer=_correct_answer_text(question, choice_text, is_frq),
        )
        if st.button(
            "Next Question",
            type="primary",
            key=f"next_{question_id}",
            use_container_width=True,
        ):
            next_clicked = True

    selected_mcq, raw_frq = question_workspace(
        prompt_md=question.get("prompt_md"),
        image_url=question.get("image_url"),
        choices=choices,
        prefix=f"ap_q_{question_id}",
        is_frq=is_frq,
        disabled=submitted,
        right_footer=_render_footer,
    )

    if submitted:
        render_explanation(
            question.get("explanation_steps_md"),
            meta=[
                ("Unit", f"{question.get('unit_number')}"),
                ("Topic", str(question.get("topic_tag", "practice"))),
                ("Format", "Free response" if is_frq else "Multiple choice"),
                ("Time", f"{state.get('elapsed', 0)}s"),
            ],
        )
        if next_clicked:
            _advance_question(state, question_id, len(questions))
            st.rerun()
        return

    if not submit_clicked:
        return

    clean_response = selected_mcq if not is_frq else raw_frq.strip()
    if not clean_response:
        st.error(
            "Enter an answer first." if is_frq else "Choose an answer choice before submitting."
        )
        return

    is_correct = (
        check_frq_answer(clean_response, question.get("accepted_answers_json") or [])
        if is_frq
        else mcq_is_correct(clean_response, question.get("correct_answer"))
    )
    elapsed = max(1, round(time.time() - float(state.get("shown_at") or time.time())))
    try:
        db.record_attempt(user_id, question, clean_response, is_correct, elapsed)
    except Exception:  # noqa: BLE001
        st.error("Could not log that attempt. Check the connection and try again.")
        return

    if is_correct:
        mastered_ids.add(question_id)

    state.update(
        {
            "submitted": True,
            "is_correct": is_correct,
            "response": clean_response,
            "elapsed": elapsed,
        }
    )
    st.session_state["practice_state"] = state
    st.rerun()


main()
