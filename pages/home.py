"""EasyAP dashboard: course selection, AP score card, metrics, and weak units."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scoring import MIN_ATTEMPTS_FOR_SCORE, CourseSummary, attempt_question, summarize_attempts
from supabase_client import (
    cached_courses,
    current_user,
    current_user_id,
    format_eastern,
    get_db,
)
from ui_theme import course_unit_labels, hud, topbar


def _load_course(db, user_id: str, course: dict) -> tuple[CourseSummary, list[dict]]:
    progress = db.get_course_progress(user_id, course["slug"])
    attempts = db.list_attempts(user_id, course["slug"], limit=300)
    return summarize_attempts(attempts, progress, course_slug=course["slug"]), attempts


def _render_score_card(summary) -> None:
    score = summary.estimated_ap_score
    with st.container(border=True):
        st.caption("Estimated AP Score")
        st.markdown(
            f'<div class="ap-score">{score if score else "N/A"}</div>',
            unsafe_allow_html=True,
        )
        if score is None:
            remaining = max(0, MIN_ATTEMPTS_FOR_SCORE - summary.attempts_count)
            st.caption(f"Unlocks after {remaining} more attempts in this course.")
        else:
            st.progress(
                max(0.0, min(1.0, score / 5)),
                text=f"{score} of 5 · from {summary.attempts_count} logged attempts",
            )


def _render_metrics(summary) -> None:
    accuracy_col, streak_col, attempts_col = st.columns(3)
    with accuracy_col:
        with st.container(border=True):
            st.metric("Accuracy", f"{summary.accuracy_pct:.0f}%")
    with streak_col:
        with st.container(border=True):
            st.metric("Current streak", summary.current_streak)
    with attempts_col:
        with st.container(border=True):
            st.metric("Attempts", summary.attempts_count)


def _practice_unit(course: dict, unit_number: int) -> None:
    label = course_unit_labels(course).get(unit_number)
    if label:
        st.session_state["_pending_practice_unit"] = (course["slug"], label)
    st.session_state["selected_course_slug"] = course["slug"]
    st.switch_page("pages/practice.py")


def _unit_accuracy(summary) -> dict[int, float]:
    accuracy: dict[int, float] = {}
    for unit_number in sorted(summary.unit_totals):
        totals = summary.unit_totals[unit_number]
        accuracy[unit_number] = 100.0 * totals["correct"] / totals["attempts"]
    return accuracy


def _render_unit_chart(summary) -> None:
    with st.container(border=True):
        st.markdown("**Unit accuracy**")
        accuracy = _unit_accuracy(summary)
        if not accuracy:
            st.caption(
                "Unit accuracy appears after your first logged attempt in this course."
            )
            return
        chart = {f"Unit {number}": round(value, 1) for number, value in accuracy.items()}
        st.bar_chart(chart, height=280, use_container_width=True)


def _render_weak_units(course: dict, summary) -> None:
    with st.container(border=True):
        st.markdown("**Units to review**")
        accuracy = _unit_accuracy(summary)
        if not accuracy:
            st.caption("Attempt a few questions and your weakest units will surface here.")
            return
        labels = course_unit_labels(course)
        weak = sorted(
            ((number, value) for number, value in accuracy.items() if value < 70.0),
            key=lambda entry: entry[1],
        )
        if not weak:
            st.caption("All attempted units are at or above 70% accuracy.")
            return
        for unit_number, value in weak[:4]:
            row_label, row_action = st.columns(
                [0.75, 0.25], vertical_alignment="center", gap="small"
            )
            with row_label:
                st.markdown(f"**{labels.get(unit_number, f'Unit {unit_number}')}**")
                st.caption(f"{value:.0f}% accuracy")
            with row_action:
                if st.button(
                    "Practice unit",
                    key=f"dash_unit_{unit_number}",
                    use_container_width=True,
                ):
                    _practice_unit(course, unit_number)


def _render_recent_attempts(attempts: list[dict]) -> None:
    with st.container(border=True):
        st.markdown("**Recent attempts**")
        if not attempts:
            st.caption("No attempts yet. Start practice to build your first estimate.")
            return
        rows = []
        for attempt in attempts[:10]:
            question = attempt_question(attempt)
            rows.append(
                {
                    "Result": "Correct" if attempt.get("is_correct") else "Missed",
                    "Unit": question.get("unit_number", ""),
                    "Topic": question.get("topic_tag", ""),
                    "When (ET)": format_eastern(
                        attempt.get("created_at"), "%b %d, %I:%M %p"
                    ),
                }
            )
        st.dataframe(rows, hide_index=True, use_container_width=True)


def _render_course_picker(courses: list[dict]) -> dict:
    course_by_slug = {course["slug"]: course for course in courses}
    course_slugs = list(course_by_slug)
    saved = st.session_state.get("selected_course_slug")
    if saved not in course_by_slug:
        saved = course_slugs[0]
        st.session_state["selected_course_slug"] = saved

    filter_col, action_col = st.columns([0.68, 0.32], vertical_alignment="bottom")
    with filter_col:
        selected_slug = st.selectbox(
            "Course",
            options=course_slugs,
            index=course_slugs.index(saved),
            format_func=lambda slug: course_by_slug[slug]["title"],
            key="_dash_course_picker",
        )
        st.session_state["selected_course_slug"] = selected_slug
    with action_col:
        if st.button(
            "Start practice", type="primary", key="dash_start", use_container_width=True
        ):
            st.session_state["selected_course_slug"] = selected_slug
            st.switch_page("pages/practice.py")
    return course_by_slug[selected_slug]


def main() -> None:
    user = current_user()
    user_id = current_user_id()
    if not user or not user_id:
        st.warning("Sign in to view the dashboard.")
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

    if st.session_state.get("selected_course_slug") is None:
        try:
            saved_slug = db.get_profile(user_id).get("selected_course_slug")
        except Exception:  # noqa: BLE001
            saved_slug = None
        if saved_slug:
            st.session_state["selected_course_slug"] = saved_slug
            st.session_state["_saved_course_slug"] = saved_slug

    topbar("dashboard", "Dashboard")
    course = _render_course_picker(courses)
    st.markdown(f"#### {course['title']}")
    if st.session_state.get("_saved_course_slug") != course["slug"]:
        try:
            db.set_selected_course(user_id, course["slug"])
            st.session_state["_saved_course_slug"] = course["slug"]
        except Exception:  # noqa: BLE001, S110
            pass

    try:
        summary, attempts = _load_course(db, user_id, course)
    except Exception:  # noqa: BLE001
        st.error("Could not load dashboard data. Refresh the page and try again.")
        st.stop()

    hud(
        left=[course.get("category", "AP"), f"Exam: {course.get('exam_date', 'May 2027')}"],
        right=[f"Accuracy {summary.accuracy_pct:.0f}%"],
    )
    st.caption(f"Last practiced: {format_eastern(summary.last_attempt_at)}")

    score_col, metric_col = st.columns([0.3, 0.7], gap="large")
    with score_col:
        _render_score_card(summary)
    with metric_col:
        _render_metrics(summary)
        _render_unit_chart(summary)

    st.write("")
    _render_weak_units(course, summary)
    st.write("")
    _render_recent_attempts(attempts)


main()
