"""EasyAP entrypoint: auth gate, session setup, and page navigation."""

from __future__ import annotations

import streamlit as st

from formatting import format_math_markdown
from supabase_client import (
    AuthResult,
    clear_session,
    credentials,
    current_user,
    get_auth_db,
    get_db,
)
from ui_theme import answer_feedback, answer_input, footer, inject_css, render_explanation, wordmark

_SAMPLE_QUESTION = {
    "prompt_md": "Evaluate lim_{x -> 3} (x^2 - 9) / (x - 3).",
    "choices": [
        {"key": "A", "text": "0"},
        {"key": "B", "text": "3"},
        {"key": "C", "text": "6"},
        {"key": "D", "text": "The limit does not exist"},
    ],
    "correct_answer": "C",
    "explanation_steps_md": (
        "Factor the numerator as (x - 3)(x + 3). For x not equal to 3, cancel x - 3. "
        "Substitute x = 3 into x + 3 to get 6."
    ),
}


def _init_state() -> None:
    defaults = {
        "user": None,
        "access_token": None,
        "refresh_token": None,
        "selected_course_slug": None,
        "practice_state": {},
        "_sample_submitted": False,
        "_sample_answer": None,
        "_sample_open": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _apply_auth(result: AuthResult) -> None:
    st.session_state["user"] = {"id": result.user_id, "email": result.email}
    st.session_state["access_token"] = result.access_token
    st.session_state["refresh_token"] = result.refresh_token
    st.session_state.pop("_db_cache", None)
    st.session_state["_sample_submitted"] = False
    st.session_state["_sample_answer"] = None


def _render_sample_question() -> None:
    submitted = bool(st.session_state.get("_sample_submitted"))
    with st.container(border=True):
        st.caption("Sample Question · AP Calculus AB · Unit 1")
        st.markdown(format_math_markdown(_SAMPLE_QUESTION["prompt_md"]))
        selected, _ = answer_input(
            _SAMPLE_QUESTION["choices"],
            prefix="ap_sample",
            is_frq=False,
            disabled=submitted,
        )
        if not submitted:
            if st.button(
                "Submit Answer",
                type="primary",
                key="ap_sample_submit",
                use_container_width=True,
            ):
                if selected is None:
                    st.error("Select an answer choice before submitting.")
                else:
                    st.session_state["_sample_submitted"] = True
                    st.session_state["_sample_answer"] = selected
                    st.rerun()
            return

        chosen = st.session_state.get("_sample_answer")
        answer_feedback(
            is_correct=chosen == _SAMPLE_QUESTION["correct_answer"],
            selected_answer=chosen,
            correct_answer="C. 6",
        )
        render_explanation(
            _SAMPLE_QUESTION["explanation_steps_md"],
            meta=[("Course", "AP Calculus AB"), ("Unit", "1 · Limits")],
        )
        if st.button("Try Another", key="ap_sample_reset", use_container_width=True):
            st.session_state["_sample_submitted"] = False
            st.session_state["_sample_answer"] = None
            st.session_state.pop("ap_sample_mcq", None)
            st.session_state.pop("ap_sample_struck", None)
            st.rerun()


def _render_auth_forms() -> None:
    url, key = credentials()
    if not url or not key:
        st.error(
            "Supabase credentials are missing. Add SUPABASE_URL and "
            "SUPABASE_ANON_KEY to .streamlit/secrets.toml or .env."
        )
        return

    db = get_auth_db(url, key)
    sign_in_tab, sign_up_tab = st.tabs(["Log In", "Sign Up"])

    with sign_in_tab:
        with st.form("sign_in_form", border=False):
            email = st.text_input("Email", key="sign_in_email")
            password = st.text_input("Password", type="password", key="sign_in_password")
            submitted = st.form_submit_button(
                "Log In", type="primary", use_container_width=True
            )
        if submitted:
            result = db.sign_in(email, password)
            if result.ok:
                _apply_auth(result)
                st.rerun()
            st.error(result.error or "Unable to sign in.")

    with sign_up_tab:
        with st.form("sign_up_form", border=False):
            new_email = st.text_input("Email", key="sign_up_email")
            new_password = st.text_input(
                "Password (minimum 8 characters)", type="password", key="sign_up_password"
            )
            created = st.form_submit_button(
                "Create Account", type="primary", use_container_width=True
            )
        if created:
            result = db.sign_up(new_email, new_password)
            if result.ok and result.needs_email_confirmation:
                st.success(
                    "Account created. Check your email inbox, confirm the address, then log in."
                )
            elif result.ok:
                _apply_auth(result)
                st.rerun()
            else:
                st.error(result.error or "Unable to create the account.")


def _render_auth_gate() -> None:
    intro_col, form_col = st.columns([1.15, 0.85], gap="large")

    with intro_col:
        with st.container(border=True):
            st.markdown(wordmark("2rem"), unsafe_allow_html=True)
            st.markdown(
                "### Adaptive AP practice, organized by course and CED unit"
            )
            st.markdown(
                "Practice original questions, check free responses with symbolic math, "
                "and track an estimated AP score from 1 to 5."
            )
            st.markdown(
                "Sign in to save your progress, keep a streak, and see which units "
                "still need work before exam day."
            )
            _render_auth_forms()

    with form_col:
        with st.container(border=True):
            st.markdown("**Wave 1 launch scope**")
            st.caption(
                "17 high-leverage AP courses, CED-aligned units, SymPy-verified math and "
                "physics checkpoints, and per-course Elo tracking."
            )
            st.caption("Courses in this wave: Calculus AB and BC, Physics C: Mechanics "
                       "and E&M, Physics 1, Precalculus, Statistics, Computer Science A "
                       "and Principles, Chemistry, Biology, US History, World History, "
                       "Psychology, Macro and Microeconomics, and US Government.")
        if st.toggle("Try a sample question (no sign-up required)", key="_sample_open"):
            _render_sample_question()


def main() -> None:
    st.set_page_config(
        page_title="EasyAP",
        page_icon=":material/school:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_css()
    _init_state()

    if not current_user():
        _render_auth_gate()
        footer()
        return

    db = get_db()
    if db is None:
        st.error(
            "Unable to create a Supabase session. Check the credentials and sign in again."
        )
        clear_session()
        footer()
        return

    navigation = st.navigation(
        [
            st.Page("pages/home.py", title="Dashboard", icon=":material/space_dashboard:"),
            st.Page("pages/practice.py", title="Practice", icon=":material/edit_note:"),
        ],
        position="hidden",
    )
    navigation.run()
    footer()


if __name__ == "__main__":
    main()
