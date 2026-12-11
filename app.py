"""EasyAP entrypoint: auth gate, session setup, and page navigation."""

from __future__ import annotations

import streamlit as st

from supabase_client import (
    AuthResult,
    clear_session,
    credentials,
    current_user,
    get_auth_db,
    get_db,
)

APP_CSS = """
<style>
:root {
    --ap-paper: #F7F5EF;
    --ap-surface: #FFFFFF;
    --ap-ink: #17211B;
    --ap-muted: #5A655D;
    --ap-forest: #0F6B4F;
    --ap-amber: #A85A12;
    --ap-line: #D9D4C7;
    --ap-danger: #A83A1E;
}
.stApp {
    background-color: var(--ap-paper);
    color: var(--ap-ink);
}
.block-container {
    max-width: 1180px;
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
}
.ap-brand {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--ap-ink);
}
.ap-brand span {
    color: var(--ap-forest);
}
.ap-hero {
    max-width: 44rem;
    padding: 2.2rem 0 1.2rem 0;
}
.ap-hero h1 {
    font-size: clamp(2.2rem, 4.4vw, 3.4rem);
    line-height: 1.04;
    letter-spacing: -0.035em;
    margin: 0 0 0.9rem 0;
    color: var(--ap-ink);
}
.ap-hero p {
    font-size: 1.08rem;
    line-height: 1.6;
    color: var(--ap-muted);
    margin: 0;
}
.ap-card {
    background-color: var(--ap-surface);
    border: 1px solid var(--ap-line);
    border-radius: 12px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.9rem;
}
.ap-score {
    font-size: 3.6rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.05em;
    color: var(--ap-forest);
}
.ap-score-label {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--ap-ink);
}
.ap-muted {
    color: var(--ap-muted);
    font-size: 0.92rem;
    line-height: 1.5;
}
.ap-correct {
    color: var(--ap-forest);
    font-weight: 700;
}
.ap-wrong {
    color: var(--ap-danger);
    font-weight: 700;
}
.ap-topbar {
    border-bottom: 1px solid var(--ap-line);
    padding-bottom: 0.55rem;
    margin-bottom: 1.1rem;
}
.ap-footer {
    border-top: 1px solid var(--ap-line);
    margin-top: 2.2rem;
    padding-top: 1rem;
    color: var(--ap-muted);
    font-size: 0.8rem;
    line-height: 1.5;
}
.ap-footer a {
    color: var(--ap-forest);
    text-decoration: none;
}
.ap-footer a:hover {
    text-decoration: underline;
}
div.stButton > button {
    border-radius: 8px;
    font-weight: 650;
    min-height: 2.75rem;
}
div[data-testid="stMetricValue"] {
    font-size: 1.6rem;
    letter-spacing: -0.02em;
}
</style>
"""


def _inject_css() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def _init_state() -> None:
    defaults = {
        "user": None,
        "access_token": None,
        "refresh_token": None,
        "selected_course_slug": None,
        "practice_state": {},
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _apply_auth(result: AuthResult) -> None:
    st.session_state["user"] = {"id": result.user_id, "email": result.email}
    st.session_state["access_token"] = result.access_token
    st.session_state["refresh_token"] = result.refresh_token
    st.session_state.pop("_db_cache", None)


def _render_footer() -> None:
    st.markdown(
        '<div class="ap-footer">'
        "EasyAP is an independent study tool and is not affiliated with or endorsed by "
        "the College Board. AP is a trademark of the College Board. Scores shown in the app "
        "are estimates from practice performance, not official exam results."
        "</div>",
        unsafe_allow_html=True,
    )


def _render_auth_gate() -> None:
    intro, form = st.columns([1.15, 0.85], gap="large")

    with intro:
        st.markdown(
            '<div class="ap-hero">'
            "<h1>Adaptive AP practice, organized by course and CED unit.</h1>"
            "<p>Practice original questions, check free responses with symbolic math, and "
            "track an estimated AP score from 1 to 5 in Eastern Time.</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="ap-card">'
            '<div class="ap-score-label">Wave 1 launch scope</div>'
            '<div class="ap-muted">17 high-leverage AP courses, CED-aligned units, '
            "SymPy-verified math and physics checkpoints, and per-course Elo tracking.</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with form:  # noqa: SIM117
        with st.container(border=True):
            st.markdown('<div class="ap-brand">Easy<span>AP</span></div>', unsafe_allow_html=True)
            url, key = credentials()
            if not url or not key:
                st.error(
                    "Supabase credentials are missing. Add SUPABASE_URL and "
                    "SUPABASE_ANON_KEY to .streamlit/secrets.toml or .env."
                )
                return

            db = get_auth_db(url, key)
            sign_in_tab, sign_up_tab = st.tabs(["Sign in", "Create account"])

            with sign_in_tab:
                with st.form("sign_in_form"):
                    email = st.text_input("Email", key="sign_in_email")
                    password = st.text_input(
                        "Password", type="password", key="sign_in_password"
                    )
                    submitted = st.form_submit_button("Sign in", type="primary")
                if submitted:
                    result = db.sign_in(email, password)
                    if result.ok:
                        _apply_auth(result)
                        st.rerun()
                    st.error(result.error or "Unable to sign in.")

            with sign_up_tab:
                with st.form("sign_up_form"):
                    new_email = st.text_input("Email", key="sign_up_email")
                    new_password = st.text_input(
                        "Password", type="password", key="sign_up_password"
                    )
                    st.caption("Use at least 8 characters.")
                    created = st.form_submit_button("Create account", type="primary")
                if created:
                    result = db.sign_up(new_email, new_password)
                    if result.ok and result.needs_email_confirmation:
                        st.info("Check your email to confirm the account, then sign in.")
                    elif result.ok:
                        _apply_auth(result)
                        st.rerun()
                    else:
                        st.error(result.error or "Unable to create the account.")


def _render_topbar(db) -> None:
    brand, account, sign_out = st.columns([0.62, 0.26, 0.12], vertical_alignment="center")
    with brand:
        st.markdown('<div class="ap-brand">Easy<span>AP</span></div>', unsafe_allow_html=True)
    with account:
        user = current_user() or {}
        st.caption(f"Signed in as {user.get('email', 'student')}")
    with sign_out:
        if st.button("Sign out", key="sign_out_button", use_container_width=True):
            db.sign_out()
            clear_session()
            st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="EasyAP",
        page_icon=":material/school:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    _inject_css()
    _init_state()

    if not current_user():
        _render_auth_gate()
        _render_footer()
        return

    db = get_db()
    if db is None:
        st.error(
            "Unable to create a Supabase session. Check the credentials and sign in again."
        )
        clear_session()
        _render_footer()
        return

    navigation = st.navigation(
        [
            st.Page("pages/home.py", title="Dashboard", icon=":material/space_dashboard:"),
            st.Page("pages/practice.py", title="Practice", icon=":material/edit_note:"),
        ],
        position="hidden",
    )

    st.markdown('<div class="ap-topbar"></div>', unsafe_allow_html=True)
    _render_topbar(db)
    navigation.run()
    _render_footer()


if __name__ == "__main__":
    main()
