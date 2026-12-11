"""EasyAP dashboard: course selection, AP score card, metrics, and weak units."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scoring import MIN_ATTEMPTS_FOR_SCORE, CourseSummary, summarize_attempts
from supabase_client import (
    current_user,
    current_user_id,
    format_eastern,
    get_db,
)


def _load_dashboard(
    db, user_id: str
) -> tuple[list[dict], dict, dict, CourseSummary, list[dict]]:
    courses = db.list_courses()
    if not courses:
        return [], {}, {}, []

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
    try:
        db.set_selected_course(user_id, selected_slug)
    except Exception:  # noqa: BLE001, S110
        pass

    progress = db.get_course_progress(user_id, selected_slug)
    attempts = db.list_attempts(user_id, selected_slug, limit=300)
    summary = summarize_attempts(attempts, progress)
    return courses, course, progress, summary, attempts


def _render_score_card(summary) -> None:
    score = str(summary.estimated_ap_score) if summary.estimated_ap_score else "N/A"
    st.markdown(
        '<div class="ap-card">'
        f'<div class="ap-score">{score}</div>'
        '<div class="ap-score-label">Estimated AP score</div>'
        '<div class="ap-muted">Based on per-course Elo and recent accuracy.</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    if summary.estimated_ap_score is None:
        remaining = max(0, MIN_ATTEMPTS_FOR_SCORE - summary.attempts_count)
        st.info(f"Complete {remaining} more attempts in this course to unlock an estimate.")


def _render_metrics(summary) -> None:
    accuracy, streak, attempts = st.columns(3)
    accuracy.metric("Accuracy", f"{summary.accuracy_pct:.0f}%")
    streak.metric("Current streak", summary.current_streak)
    attempts.metric("Attempts", summary.attempts_count)
    st.caption(f"Last practiced: {format_eastern(summary.last_attempt_at)}")


def _render_weak_units(course: dict, summary) -> None:
    st.markdown("### Weak units")
    if not summary.unit_totals:
        st.info("Unit accuracy appears after your first logged attempt in this course.")
        return

    unit_titles = course.get("unit_titles") or {}
    chart: dict[str, float] = {}
    weak: list[tuple[int, float]] = []
    for unit_number in sorted(summary.unit_totals):
        totals = summary.unit_totals[unit_number]
        accuracy = 100.0 * totals["correct"] / totals["attempts"] if totals["attempts"] else 0.0
        chart[f"Unit {unit_number}"] = round(accuracy, 1)
        weak.append((unit_number, accuracy))

    st.bar_chart(chart, height=260, use_container_width=True)
    labels = []
    for unit_number, accuracy in sorted(weak, key=lambda item: item[1]):
        if accuracy >= 70.0:
            continue
        title = unit_titles.get(str(unit_number), "Unit summary")
        labels.append(f"Unit {unit_number}: {title} ({accuracy:.0f}%)")
    if labels:
        st.caption("Review targets")
        for label in labels[:4]:
            st.markdown(f"- {label}")
    else:
        st.caption("All attempted units are at or above 70% accuracy.")


def _render_recent_attempts(attempts: list[dict]) -> None:
    st.markdown("### Recent attempts")
    if not attempts:
        st.info("No attempts yet. Start practice to build your first score estimate.")
        return

    rows = []
    for attempt in attempts[:10]:
        question = attempt.get("questions") or {}
        if isinstance(question, list):
            question = question[0] if question else {}
        rows.append(
            {
                "Result": "Correct" if attempt.get("is_correct") else "Missed",
                "Unit": question.get("unit_number", ""),
                "Topic": question.get("topic_tag", ""),
                "When (ET)": format_eastern(attempt.get("created_at"), "%b %d, %I:%M %p"),
            }
        )
    st.dataframe(rows, hide_index=True, use_container_width=True)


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
        courses, course, progress, summary, attempts = _load_dashboard(db, user_id)
    except Exception:  # noqa: BLE001
        st.error("Could not load dashboard data. Refresh the page and try again.")
        st.stop()

    if not courses:
        st.warning("No courses found. Run seed.sql against the Supabase project first.")
        st.stop()

    title_col, action_col = st.columns([0.72, 0.28], vertical_alignment="center")
    with title_col:
        st.markdown(f"### {course['title']}")
        st.caption(
            f"{course.get('category', 'AP')} | Exam: {course.get('exam_date', 'May 2027')} | "
            f"Rating: {float(progress.get('rating') or 0):.0f}"
        )
    with action_col:
        if st.button("Start practice", type="primary", use_container_width=True):
            st.switch_page("pages/practice.py")

    score_col, metric_col = st.columns([0.32, 0.68], gap="large")
    with score_col:
        _render_score_card(summary)
    with metric_col:
        _render_metrics(summary)

    st.divider()
    units_col, recent_col = st.columns([0.55, 0.45], gap="large")
    with units_col:
        _render_weak_units(course, summary)
    with recent_col:
        _render_recent_attempts(attempts)


main()
