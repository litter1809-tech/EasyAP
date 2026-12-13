"""EasyAP visual system: EasySAT-derived tokens, layout, and question widgets."""

from __future__ import annotations

from collections.abc import Callable
import html
from pathlib import Path
import re

import streamlit as st
import streamlit.components.v1 as components

from formatting import format_math_markdown

_SUPERSCRIPT = str.maketrans("0123456789+-()nix", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿⁱˣ")
_SUBSCRIPT = str.maketrans("0123456789+-()n", "₀₁₂₃₄₅₆₇₈₉₊₋₍₎ₙ")
_RAW_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root {
    --ap-font: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    --ap-bg: #F8FAFC;
    --ap-surface: #FFFFFF;
    --ap-ink: #0F172A;
    --ap-body: #475569;
    --ap-muted: #64748B;
    --ap-line: #E2E8F0;
    --ap-accent: #2563EB;
    --ap-accent-strong: #1D4ED8;
    --ap-accent-soft: #EFF6FF;
    --ap-accent-line: #BFDBFE;
    --ap-slate-100: #F1F5F9;
    --ap-slate-700: #334155;
}
#MainMenu,
footer,
[data-testid="stToolbarActions"],
[data-testid="stAppDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stHeaderActionElements"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] {
    display: none !important;
}
header[data-testid="stHeader"] {
    background: transparent !important;
    pointer-events: none !important;
}
header[data-testid="stHeader"] button {
    pointer-events: auto !important;
}
.stApp {
    background-color: var(--ap-bg);
    color: var(--ap-ink);
    font-family: var(--ap-font);
    -webkit-font-smoothing: antialiased;
}
.stApp p,
.stApp li,
.stApp button,
.stApp input,
.stApp label,
.stApp h1,
.stApp h2,
.stApp h3 {
    font-family: var(--ap-font);
}
.block-container {
    max-width: 1180px;
    padding-top: 1.1rem;
    padding-bottom: 2.5rem;
}
.ap-brand {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--ap-ink);
    line-height: 1.1;
}
.ap-brand span {
    color: var(--ap-accent);
}
.ap-account {
    text-align: right;
    font-size: 0.82rem;
    color: var(--ap-muted);
    overflow-wrap: anywhere;
}
.ap-page-title {
    margin: 0.85rem 0 0.55rem;
    font-size: 1.85rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--ap-ink);
}
.ap-hud {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    flex-wrap: wrap;
    background-color: var(--ap-surface);
    border: 1px solid var(--ap-line);
    border-radius: 12px;
    padding: 0.6rem 1rem;
    margin-bottom: 0.9rem;
}
.ap-hud-group {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}
.ap-badge {
    display: inline-flex;
    align-items: center;
    background-color: var(--ap-slate-100);
    color: var(--ap-slate-700);
    border-radius: 9999px;
    font-size: 0.82rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
}
.ap-badge-accent {
    background-color: var(--ap-accent-soft);
    color: var(--ap-accent-strong);
    border: 1px solid var(--ap-accent-line);
}
.ap-helper-tip {
    background-color: var(--ap-bg);
    border: 1px solid var(--ap-line);
    border-radius: 10px;
    padding: 0.6rem 0.85rem;
    margin-top: 0.65rem;
    font-size: 0.88rem;
    color: var(--ap-body);
    line-height: 1.45;
}
[class*="st-key-ap_left_card_"] {
    background-color: var(--ap-surface) !important;
    border: 1px solid var(--ap-line) !important;
    border-radius: 12px !important;
    padding: 1.5rem !important;
}
[class*="st-key-ap_left_card_"] p,
[class*="st-key-ap_left_card_"] li {
    font-size: 1.12rem !important;
    line-height: 1.65 !important;
    color: var(--ap-ink);
}
[class*="st-key-ap_left_card_"] p {
    margin-bottom: 0.75rem !important;
}
.katex-display {
    overflow-x: auto;
    overflow-y: hidden;
    max-width: 100%;
    padding: 0.2rem 0;
}
[class^="st-key-choice_row_"],
[class*=" st-key-choice_row_"] {
    min-height: 52px;
    height: auto !important;
    background-color: var(--ap-surface);
    border: 1px solid var(--ap-line);
    border-radius: 12px;
    padding: 0.35rem 0.75rem !important;
    margin-bottom: 0.5rem;
}
[class^="st-key-choice_row_"] [data-testid="stHorizontalBlock"],
[class*=" st-key-choice_row_"] [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 0.25rem !important;
}
[class^="st-key-choice_row_"] [data-testid="stElementContainer"],
[class*=" st-key-choice_row_"] [data-testid="stElementContainer"] {
    margin-bottom: 0 !important;
}
@media (prefers-reduced-motion: no-preference) {
    [class^="st-key-choice_row_"],
    [class*=" st-key-choice_row_"] {
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }
}
@media (hover: hover) {
    [class^="st-key-choice_row_"]:hover,
    [class*=" st-key-choice_row_"]:hover {
        border-color: var(--ap-accent);
        background-color: var(--ap-accent-soft);
    }
}
[class^="st-key-choice_row_"]:has(button[kind="primary"]),
[class*=" st-key-choice_row_"]:has(button[kind="primary"]),
[class^="st-key-choice_row_"]:has(button[data-testid="stBaseButton-primary"]),
[class*=" st-key-choice_row_"]:has(button[data-testid="stBaseButton-primary"]) {
    border: 2px solid var(--ap-accent);
    background-color: var(--ap-accent-soft);
}
[class^="st-key-choice_row_"] [class*="_choice_"] button,
[class*=" st-key-choice_row_"] [class*="_choice_"] button {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    padding: 0.65rem 0.5rem !important;
    border-radius: 8px !important;
    min-height: 2.75rem;
    height: auto !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    line-height: 1.45 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: var(--ap-ink) !important;
    font-weight: 500;
    -webkit-text-fill-color: var(--ap-ink);
    font-size: 1.02rem !important;
    font-variant: normal !important;
    text-transform: none !important;
}
[class^="st-key-choice_row_"] [class*="_choice_"] button > div,
[class*=" st-key-choice_row_"] [class*="_choice_"] button > div,
[class^="st-key-choice_row_"] [class*="_choice_"] button [data-testid="stMarkdownContainer"],
[class*=" st-key-choice_row_"] [class*="_choice_"] button [data-testid="stMarkdownContainer"],
[class^="st-key-choice_row_"] [class*="_choice_"] button p,
[class*=" st-key-choice_row_"] [class*="_choice_"] button p {
    text-align: left !important;
    justify-content: flex-start !important;
    width: 100% !important;
    margin: 0 !important;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    overflow-wrap: break-word !important;
    line-height: 1.5 !important;
    font-family: var(--ap-font) !important;
    font-size: 1.02rem !important;
    font-variant: normal !important;
}
[class^="st-key-choice_row_"] [class*="_choice_"] button strong,
[class*=" st-key-choice_row_"] [class*="_choice_"] button strong {
    width: auto !important;
    font-weight: 700 !important;
}
[class^="st-key-choice_row_"] [class*="_choice_"] button[kind="primary"],
[class*=" st-key-choice_row_"] [class*="_choice_"] button[kind="primary"],
[class^="st-key-choice_row_"] [class*="_choice_"] button[data-testid="stBaseButton-primary"],
[class*=" st-key-choice_row_"] [class*="_choice_"] button[data-testid="stBaseButton-primary"] {
    color: #1E3A8A !important;
    -webkit-text-fill-color: #1E3A8A;
    font-weight: 600 !important;
}
[class^="st-key-choice_row_"] [class*="_choice_"] button:disabled,
[class*=" st-key-choice_row_"] [class*="_choice_"] button:disabled {
    opacity: 1 !important;
    color: var(--ap-body) !important;
    -webkit-text-fill-color: var(--ap-body);
    cursor: default !important;
}
[class^="st-key-choice_row_"] [class*="_choice_"] button[data-testid="stBaseButton-primary"]:disabled,
[class*=" st-key-choice_row_"] [class*="_choice_"] button[data-testid="stBaseButton-primary"]:disabled {
    color: #1E3A8A !important;
    -webkit-text-fill-color: #1E3A8A;
}
[class^="st-key-choice_row_"] [class*="_crossout_"],
[class*=" st-key-choice_row_"] [class*="_crossout_"] {
    opacity: 0;
}
@media (prefers-reduced-motion: no-preference) {
    [class^="st-key-choice_row_"] [class*="_crossout_"],
    [class*=" st-key-choice_row_"] [class*="_crossout_"] {
        transition: opacity 0.15s ease;
    }
}
[class^="st-key-choice_row_"]:hover [class*="_crossout_"],
[class*=" st-key-choice_row_"]:hover [class*="_crossout_"],
[class^="st-key-choice_row_"][class*="_struck"] [class*="_crossout_"],
[class*=" st-key-choice_row_"][class*="_struck"] [class*="_crossout_"] {
    opacity: 1;
}
[class^="st-key-choice_row_"] [class*="_crossout_"] button,
[class*=" st-key-choice_row_"] [class*="_crossout_"] button {
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
    color: var(--ap-muted) !important;
    -webkit-text-fill-color: var(--ap-muted);
    padding: 0.25rem !important;
    min-height: 2rem !important;
    border-radius: 9999px !important;
    font-size: 1rem !important;
}
[class^="st-key-choice_row_"] [class*="_crossout_"] button:hover:not(:disabled),
[class*=" st-key-choice_row_"] [class*="_crossout_"] button:hover:not(:disabled) {
    background-color: var(--ap-line) !important;
    color: var(--ap-ink) !important;
}
[class^="st-key-choice_row_"][class*="_struck"],
[class*=" st-key-choice_row_"][class*="_struck"] {
    background-color: var(--ap-slate-100) !important;
    border-color: transparent !important;
}
[class^="st-key-choice_row_"][class*="_struck"] [class*="_choice_"] button,
[class*=" st-key-choice_row_"][class*="_struck"] [class*="_choice_"] button {
    opacity: 0.35 !important;
    position: relative;
}
[class^="st-key-choice_row_"][class*="_struck"] [class*="_choice_"] button::after,
[class*=" st-key-choice_row_"][class*="_struck"] [class*="_choice_"] button::after {
    content: "";
    position: absolute;
    left: 0.5rem;
    right: 0.5rem;
    top: 50%;
    border-top: 2.5px solid var(--ap-ink);
    pointer-events: none;
}
.st-key-ap_nav button {
    min-height: 2.4rem !important;
    font-size: 0.92rem !important;
}
.st-key-ap_nav button[kind="secondary"],
.st-key-ap_nav button[data-testid="stBaseButton-secondary"] {
    border: none !important;
    background: transparent !important;
    color: var(--ap-slate-700) !important;
    box-shadow: none !important;
}
.st-key-ap_nav button[kind="secondary"]:hover,
.st-key-ap_nav button[data-testid="stBaseButton-secondary"]:hover {
    background-color: var(--ap-slate-100) !important;
    color: var(--ap-ink) !important;
}
div.stButton > button:focus-visible,
.st-key-ap_nav button:focus-visible {
    outline: 2px solid var(--ap-accent) !important;
    outline-offset: 2px !important;
}
.ap-score {
    font-size: 3.6rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.05em;
    color: var(--ap-accent);
}
.ap-footer {
    border-top: 1px solid var(--ap-line);
    margin-top: 2.2rem;
    padding-top: 1rem;
    text-align: center;
    color: var(--ap-muted);
    font-size: 0.75rem;
    line-height: 1.55;
}
.ap-footer a {
    color: var(--ap-muted);
    text-decoration: none;
    margin: 0 0.45rem;
}
.ap-footer a:hover {
    color: var(--ap-ink);
    text-decoration: underline;
}
[data-testid="stSelectbox"] [data-baseweb="select"] {
    cursor: pointer;
}
[data-testid="stSelectbox"] input {
    caret-color: transparent !important;
    pointer-events: none !important;
    cursor: pointer !important;
    user-select: none !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] li {
    font-family: inherit !important;
    font-size: 1rem !important;
    line-height: 1.55 !important;
}
[data-testid="stAlert"] code {
    font-family: inherit !important;
    font-size: 1rem !important;
    background: transparent !important;
    padding: 0 !important;
}
[data-testid="stMetricValue"] {
    letter-spacing: -0.02em;
}
.katex {
    font-size: 1.06em;
}
</style>
"""
_CSS = re.sub(r"\s+", " ", _RAW_CSS).strip()

_MATH_WRAPPER_RE = re.compile(r"\${1,2}([^$]*)\${1,2}")
_SQRT_BRACE_RE = re.compile(r"\\sqrt\{([^{}]*)\}")
_SQRT_PAREN_RE = re.compile(r"\bsqrt\(([^()]*)\)")
_SUP_BRACE_RE = re.compile(r"\^\{([^{}]*)\}")
_SUP_PAREN_RE = re.compile(r"\^\(([^()]*)\)")
_SUP_TOKEN_RE = re.compile(r"\^(-?\d+|[a-zA-Z]|[+-]|°)")
_SUB_BRACE_RE = re.compile(r"_\{([^{}]*)\}")
_SUB_TOKEN_RE = re.compile(r"(?<=[\w\]])_([0-9a-zA-Z⊥])")
_FRAC_RE = re.compile(r"\\frac\{([^{}]*)\}\{([^{}]*)\}")
_TEXT_RE = re.compile(r"\\text\{([^{}]*)\}")
_TIMES_RE = re.compile(r"(?<=[0-9a-zA-Z)π])\s*\*\s*(?=[0-9a-zA-Z(√π])")
_SCI_E_RE = re.compile(r"(?<![A-Za-z0-9_.])(?P<coef>\d+(?:\.\d+)?)[eE](?P<exp>[+-]?\d+)\b")
_PLAIN_SYMBOLS: tuple[tuple[str, str], ...] = (
    ("\\times", "×"),
    ("\\cdot", "·"),
    ("\\pi", "π"),
    ("\\infty", "∞"),
    ("\\le", "≤"),
    ("\\ge", "≥"),
    ("\\neq", "≠"),
    ("\\approx", "≈"),
    ("\\pm", "±"),
    ("\\alpha", "α"),
    ("\\beta", "β"),
    ("\\gamma", "γ"),
    ("\\delta", "δ"),
    ("\\Delta", "Δ"),
    ("\\epsilon", "ε"),
    ("\\theta", "θ"),
    ("\\lambda", "λ"),
    ("\\mu", "μ"),
    ("\\sigma", "σ"),
    ("\\Sigma", "Σ"),
    ("\\omega", "ω"),
    ("\\Omega", "Ω"),
    ("\\phi", "φ"),
    ("\\rho", "ρ"),
    ("\\circ", "°"),
    ("\\gg", "≫"),
    ("\\ll", "≪"),
    ("\\ln", "ln"),
    ("\\log", "log"),
    ("\\perp", "⊥"),
    ("\\tau", "τ"),
)
_PLAIN_WORD_SYMBOLS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\binfinity\b", flags=re.IGNORECASE), "∞"),
    (re.compile(r"\bpi\b", flags=re.IGNORECASE), "π"),
    (re.compile(r"\bnot\s+equal\s+to\b", flags=re.IGNORECASE), "≠"),
    (re.compile(r"\bgreater\s+than\s+or\s+equal\s+to\b", flags=re.IGNORECASE), "≥"),
    (re.compile(r"\bless\s+than\s+or\s+equal\s+to\b", flags=re.IGNORECASE), "≤"),
    (re.compile(r"\bplus\s+or\s+minus\b", flags=re.IGNORECASE), "±"),
    (re.compile(r"\bapproximately\s+equal\s+to\b", flags=re.IGNORECASE), "≈"),
    (re.compile(r"\bmicrocoulombs?\b", flags=re.IGNORECASE), "μC"),
    (re.compile(r"\bmicrofarads?\b", flags=re.IGNORECASE), "μF"),
    (re.compile(r"\bmicrometers?\b", flags=re.IGNORECASE), "μm"),
    (re.compile(r"\bmicroamperes?\b", flags=re.IGNORECASE), "μA"),
    (re.compile(r"(\d+(?:\.\d+)?)\s*degrees?\b", flags=re.IGNORECASE), r"\1°"),
    (re.compile(r"(\d+(?:\.\d+)?)\s*ohms?\b", flags=re.IGNORECASE), r"\1 Ω"),
    (re.compile(r"\balpha\b"), "α"),
    (re.compile(r"\bbeta\b"), "β"),
    (re.compile(r"\bgamma\b"), "γ"),
    (re.compile(r"\bdelta\b"), "δ"),
    (re.compile(r"\bDelta\b"), "Δ"),
    (re.compile(r"\bepsilon\b"), "ε"),
    (re.compile(r"\btheta\b"), "θ"),
    (re.compile(r"\blambda\b"), "λ"),
    (re.compile(r"\bmu\b"), "μ"),
    (re.compile(r"\bsigma\b"), "σ"),
    (re.compile(r"\bSigma\b"), "Σ"),
    (re.compile(r"\bomega\b"), "ω"),
    (re.compile(r"\bOmega\b"), "Ω"),
    (re.compile(r"\bphi\b"), "φ"),
    (re.compile(r"\brho\b"), "ρ"),
    (re.compile(r"\btau\b"), "τ"),
)


def _replace_sci_e(match: re.Match[str]) -> str:
    exponent = match.group("exp").lstrip("+")
    return f"{match.group('coef')}×10{exponent.translate(_SUPERSCRIPT)}"


def plain_math(text: str | None) -> str:
    """Convert LaTeX-ish choice text to unicode so button labels stay readable."""
    if not text:
        return ""
    out = str(text)
    for latex_cmd, symbol in _PLAIN_SYMBOLS:
        out = out.replace(latex_cmd, symbol)
    out = _MATH_WRAPPER_RE.sub(lambda match: match.group(1), out)
    out = _SCI_E_RE.sub(_replace_sci_e, out)
    out = _FRAC_RE.sub(lambda match: f"{match.group(1)}/{match.group(2)}", out)
    out = _TEXT_RE.sub(lambda match: match.group(1), out)
    out = _SQRT_BRACE_RE.sub(lambda match: f"√({match.group(1)})", out)
    out = _SQRT_PAREN_RE.sub(lambda match: f"√({match.group(1)})", out)
    out = _SUP_BRACE_RE.sub(lambda match: match.group(1).translate(_SUPERSCRIPT), out)
    out = _SUP_PAREN_RE.sub(lambda match: match.group(1).translate(_SUPERSCRIPT), out)
    out = _SUP_TOKEN_RE.sub(lambda match: match.group(1).translate(_SUPERSCRIPT), out)
    out = _SUB_BRACE_RE.sub(lambda match: match.group(1).translate(_SUBSCRIPT), out)
    out = _SUB_TOKEN_RE.sub(lambda match: match.group(1).translate(_SUBSCRIPT), out)
    out = _TIMES_RE.sub("×", out)
    for pattern, symbol in _PLAIN_WORD_SYMBOLS:
        out = pattern.sub(symbol, out)
    out = out.replace("->", "→").replace("<=", "≤").replace(">=", "≥").replace("!=", "≠")
    return re.sub(r"\s{2,}", " ", out.replace("\\", "")).strip()


def inject_css() -> None:
    """Inject the EasySAT-derived design system once per page render."""
    st.markdown(_CSS, unsafe_allow_html=True)


def wordmark(size: str = "1.35rem") -> str:
    """Return the text wordmark used in the top bar and auth card."""
    return (
        f'<div class="ap-brand" style="font-size: {size};">Easy<span>AP</span></div>'
    )


def course_unit_labels(course: dict) -> dict[int, str]:
    """Return sorted {unit_number: 'Unit N: Title'} labels for a course."""
    unit_titles = course.get("unit_titles") or {}
    if isinstance(unit_titles, list):
        unit_titles = {str(index + 1): title for index, title in enumerate(unit_titles)}
    pairs: list[tuple[int, str]] = []
    for key, title in unit_titles.items():
        try:
            number = int(key)
        except (TypeError, ValueError):
            continue
        pairs.append((number, f"Unit {number}: {title}"))
    return dict(sorted(pairs))


def topbar(active: str, title: str) -> None:
    """Render the shared header: brand, title, page tabs, account, and sign-out."""
    from supabase_client import clear_session, current_user, get_db

    brand_col, account_col, out_col = st.columns(
        [0.58, 0.3, 0.12], vertical_alignment="center"
    )
    with brand_col:
        st.markdown(wordmark(), unsafe_allow_html=True)
    with account_col:
        user = current_user() or {}
        email_safe = html.escape(str(user.get("email", "student")))
        st.markdown(
            f'<div class="ap-account">Signed in as {email_safe}</div>',
            unsafe_allow_html=True,
        )
    with out_col:
        if st.button("Sign out", key="sign_out_button", use_container_width=True):
            db = get_db()
            if db is not None:
                db.sign_out()
            clear_session()
            st.rerun()
    st.markdown(
        f'<h2 class="ap-page-title">{html.escape(title)}</h2>',
        unsafe_allow_html=True,
    )
    with st.container(key="ap_nav"):
        dashboard_col, practice_col = st.columns(2, gap="small")
        with dashboard_col:
            if st.button(
                "Dashboard",
                key="nav_dashboard",
                type="primary" if active == "dashboard" else "secondary",
                use_container_width=True,
            ):
                st.switch_page("pages/home.py")
        with practice_col:
            if st.button(
                "Practice",
                key="nav_practice",
                type="primary" if active == "practice" else "secondary",
                use_container_width=True,
            ):
                st.switch_page("pages/practice.py")


def hud(*, left: list[str], right: list[str], accent: str | None = None) -> None:
    """Render the Whiteboard-style badge bar above the question workspace."""
    left_html = "".join(
        f'<span class="ap-badge">{html.escape(str(badge))}</span>' for badge in left
    )
    right_badges = [
        f'<span class="ap-badge">{html.escape(str(badge))}</span>' for badge in right
    ]
    if accent:
        right_badges.append(
            f'<span class="ap-badge ap-badge-accent">{html.escape(str(accent))}</span>'
        )
    st.markdown(
        f'<div class="ap-hud">'
        f'<div class="ap-hud-group">{left_html}</div>'
        f'<div class="ap-hud-group">{"".join(right_badges)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


_ROOT = Path(__file__).resolve().parent


def _resolve_image_source(image_url: str | None) -> str | None:
    if not image_url:
        return None
    raw = str(image_url).strip()
    if not raw:
        return None
    if raw.startswith(("http://", "https://")):
        return raw
    candidate = (_ROOT / raw).resolve()
    if candidate.is_file():
        return str(candidate)
    return None


def prompt_card(
    prompt_md: str | None,
    *,
    prefix: str,
    image_url: str | None = None,
) -> None:
    """Render the left question panel with optional diagram and Bluebook-style body text."""
    body = format_math_markdown(prompt_md) or "Question prompt unavailable."
    image_src = _resolve_image_source(image_url)
    with st.container(key=f"ap_left_card_{prefix}", border=True):
        if image_src:
            st.image(image_src, use_container_width=True)
        st.markdown(body)


def _toggle_choice(mcq_key: str, choice_key: str) -> None:
    current = st.session_state.get(mcq_key)
    st.session_state[mcq_key] = None if current == choice_key else choice_key


def _toggle_strike(struck_key: str, choice_key: str) -> None:
    struck = set(st.session_state.get(struck_key, set()))
    if choice_key in struck:
        struck.remove(choice_key)
    else:
        struck.add(choice_key)
    st.session_state[struck_key] = struck


@st.fragment
def _choice_rows(choices: list[dict], *, prefix: str, disabled: bool) -> None:
    mcq_key = f"{prefix}_mcq"
    struck_key = f"{prefix}_struck"
    selected = st.session_state.get(mcq_key)
    struck = st.session_state.get(struck_key, set())

    for choice in choices:
        key = str(choice.get("key") or "")
        if not key:
            continue
        label_text = plain_math(choice.get("text")) or " "
        is_struck = key in struck
        label = f"~~**{key}.** {label_text}~~" if is_struck else f"**{key}.** {label_text}"
        row_key = (
            f"choice_row_{prefix}_{key}_struck"
            if is_struck
            else f"choice_row_{prefix}_{key}"
        )
        with st.container(key=row_key):
            choice_col, crossout_col = st.columns(
                [0.9, 0.1], vertical_alignment="center", gap="small"
            )
            with choice_col:
                st.button(
                    label,
                    key=f"{prefix}_choice_{key}",
                    type="primary" if selected == key else "secondary",
                    use_container_width=True,
                    disabled=disabled,
                    on_click=_toggle_choice,
                    args=(mcq_key, key),
                )
            with crossout_col:
                st.button(
                    "⊘",
                    key=f"{prefix}_crossout_{key}",
                    type="secondary",
                    use_container_width=True,
                    disabled=disabled,
                    help=(
                        f"Undo elimination of choice {key}"
                        if is_struck
                        else f"Eliminate choice {key}"
                    ),
                    on_click=_toggle_strike,
                    args=(struck_key, key),
                )


def answer_input(
    choices: list[dict],
    *,
    prefix: str,
    is_frq: bool,
    disabled: bool,
) -> tuple[str | None, str]:
    """Render MCQ rows or the FRQ field and return the current answer state."""
    if is_frq:
        st.text_input(
            "Your Answer",
            key=f"{prefix}_frq",
            placeholder="Exact value or expression, e.g. 3/2",
            help=(
                "Enter an exact value. Fractions, decimals, and scientific notation "
                "are all accepted when they are equivalent."
            ),
            disabled=disabled,
        )
        st.caption("Accepts integers, fractions, decimals, or scientific notation")
        return None, str(st.session_state.get(f"{prefix}_frq") or "")

    if not choices:
        st.warning("This question has no answer choices on record.")
        return None, ""

    st.markdown("**Your Answer**")
    _choice_rows(choices, prefix=prefix, disabled=disabled)
    return st.session_state.get(f"{prefix}_mcq"), ""


def question_workspace(
    *,
    prompt_md: str | None,
    choices: list[dict],
    prefix: str,
    is_frq: bool,
    disabled: bool = False,
    right_footer: Callable[[], None] | None = None,
    image_url: str | None = None,
) -> tuple[str | None, str]:
    """Render the split-pane question layout and answer controls."""
    left_col, right_col = st.columns([1.1, 1], gap="large")
    with left_col:
        prompt_card(prompt_md, prefix=prefix, image_url=image_url)
    with right_col:
        selected_mcq, raw_frq = answer_input(
            choices, prefix=prefix, is_frq=is_frq, disabled=disabled
        )
        if right_footer is not None:
            right_footer()
    return selected_mcq, raw_frq


def answer_feedback(
    *,
    is_correct: bool,
    selected_answer: str | None,
    correct_answer: str,
) -> None:
    """Render the post-submit correctness alert in EasySAT wording."""
    chosen = plain_math(selected_answer) or "no answer"
    if is_correct:
        st.success(f"Correct! Your answer: **{chosen}**")
    else:
        st.error(
            f"Incorrect. You answered **{chosen}**. "
            f"Correct answer: **{plain_math(correct_answer)}**."
        )


def hint(text: str) -> None:
    """Render the collapsible hint slot placed under the submit button."""
    with st.expander("💡 Hint", expanded=False):
        st.markdown(
            f'<div class="ap-helper-tip">{html.escape(text)}</div>',
            unsafe_allow_html=True,
        )


def render_explanation(
    explanation_md: str | None,
    *,
    meta: list[tuple[str, str]],
    expanded: bool = True,
) -> None:
    """Render the core takeaway and clean solution blocks inside one expander."""
    with st.expander("Explanation & Strategy", expanded=expanded):
        if meta:
            columns = st.columns(len(meta))
            for column, (label, value) in zip(columns, meta):
                with column:
                    st.caption(label)
                    st.markdown(f"**{value}**")
        clean = format_math_markdown(explanation_md) or "No explanation available."
        takeaway = re.split(
            r"(?<!\bNo\.)(?<!\bv\.)(?<!\bvs\.)(?<!\bCo\.)(?<!\bDr\.)(?<!\bJr\.)(?<!\bSt\.)(?<=[.!?])\s+",
            (explanation_md or "").strip(),
            maxsplit=1,
        )[0]
        st.markdown("### Core Takeaway")
        st.markdown(format_math_markdown(takeaway) if takeaway else "No takeaway recorded.")
        st.markdown("### Clean Solution")
        st.markdown(clean)


def footer() -> None:
    """Render the trademark and estimation disclaimer."""
    st.markdown(
        '<div class="ap-footer">'
        "EasyAP is an independent study tool and is not affiliated with or endorsed by "
        "the College Board. AP is a trademark of the College Board. Scores shown in the app "
        "are estimates from practice performance, not official exam results."
        "</div>",
        unsafe_allow_html=True,
    )


def floating_desmos(open_now: bool, url: str = "https://www.desmos.com/calculator") -> None:
    """Render or toggle a draggable, resizable floating Desmos window in the parent DOM."""
    safe_url = html.escape(url, quote=True)
    open_js = "true" if open_now else "false"
    components.html(
        f"""
        <script>
        (function() {{
            const doc = window.parent.document;
            const ctrlId = "easyap-desmos-ctrl-v4";
            if (!doc.getElementById(ctrlId)) {{
                const s = doc.createElement("script");
                s.id = ctrlId;
                s.textContent = `
                (function() {{
                    if (window.__easyapDesmosCtrl === 4) return;
                    window.__easyapDesmosCtrl = 4;
                    let mode = null, startX = 0, startY = 0, startL = 0, startT = 0, startW = 0, startH = 0;

                    function getParts() {{
                        const win = document.getElementById("easyap-desmos-win");
                        if (!win) return null;
                        return {{
                            win,
                            bar: document.getElementById("easyap-desmos-bar"),
                            frame: document.getElementById("easyap-desmos-frame"),
                        }};
                    }}

                    function stopMode() {{
                        if (!mode) return;
                        mode = null;
                        const p = getParts();
                        if (p && p.bar) p.bar.style.cursor = "grab";
                        if (p && p.frame) p.frame.style.pointerEvents = "auto";
                    }}

                    window.addEventListener("mousedown", function(e) {{
                        if (e.button !== 0) return;
                        if (e.target && e.target.closest && e.target.closest("#easyap-desmos-close")) {{
                            const p = getParts();
                            if (p) p.win.style.display = "none";
                            return;
                        }}
                        if (e.target && e.target.closest && e.target.closest("#easyap-desmos-ext")) return;

                        const grip = e.target && e.target.closest && e.target.closest("#easyap-desmos-grip");
                        const bar = e.target && e.target.closest && e.target.closest("#easyap-desmos-bar");
                        if (!grip && !bar) return;

                        const p = getParts();
                        if (!p) return;
                        const rect = p.win.getBoundingClientRect();
                        p.win.style.setProperty("left", rect.left + "px", "important");
                        p.win.style.setProperty("top", rect.top + "px", "important");
                        p.win.style.setProperty("right", "auto", "important");
                        p.win.style.setProperty("bottom", "auto", "important");
                        startL = rect.left;
                        startT = rect.top;
                        startW = rect.width;
                        startH = rect.height;
                        startX = e.clientX;
                        startY = e.clientY;
                        mode = grip ? "resize" : "drag";
                        if (p.bar && mode === "drag") p.bar.style.cursor = "grabbing";
                        if (p.frame) p.frame.style.pointerEvents = "none";
                        e.preventDefault();
                    }}, true);

                    window.addEventListener("mousemove", function(e) {{
                        if (!mode) return;
                        const p = getParts();
                        if (!p) {{ mode = null; return; }}
                        if (mode === "drag") {{
                            const maxL = Math.max(0, window.innerWidth - 120);
                            const maxT = Math.max(0, window.innerHeight - 60);
                            const nextL = Math.min(maxL, Math.max(0, startL + (e.clientX - startX)));
                            const nextT = Math.min(maxT, Math.max(0, startT + (e.clientY - startY)));
                            p.win.style.setProperty("left", nextL + "px", "important");
                            p.win.style.setProperty("top", nextT + "px", "important");
                        }} else if (mode === "resize") {{
                            const nextW = Math.min(window.innerWidth * 0.95, Math.max(320, startW + (e.clientX - startX)));
                            const nextH = Math.min(window.innerHeight * 0.9, Math.max(260, startH + (e.clientY - startY)));
                            p.win.style.setProperty("width", nextW + "px", "important");
                            p.win.style.setProperty("height", nextH + "px", "important");
                        }}
                    }}, true);

                    window.addEventListener("mouseup", stopMode, true);
                    window.addEventListener("blur", stopMode);
                }})();
                `;
                doc.head.appendChild(s);
            }}

            const id = "easyap-desmos-win";
            const ver = "4";
            let win = doc.getElementById(id);
            const shouldOpen = {open_js};

            if (!shouldOpen) {{
                if (win) win.style.display = "none";
                return;
            }}

            if (win && win.dataset.ver === ver) {{
                win.style.display = "flex";
                return;
            }}
            if (win) win.remove();

            win = doc.createElement("div");
            win.id = id;
            win.dataset.ver = ver;
            win.style.cssText = [
                "position:fixed",
                "right:24px",
                "bottom:24px",
                "width:540px",
                "height:430px",
                "min-width:320px",
                "min-height:260px",
                "max-width:95vw",
                "max-height:90vh",
                "z-index:99999",
                "display:flex",
                "flex-direction:column",
                "background:#FFFFFF",
                "border:1px solid #CBD5E1",
                "border-radius:12px",
                "box-shadow:0 20px 45px rgba(15,23,42,0.18)",
                "overflow:hidden",
                "font-family:Inter,-apple-system,BlinkMacSystemFont,sans-serif"
            ].join(";");

            const bar = doc.createElement("div");
            bar.id = "easyap-desmos-bar";
            bar.style.cssText = [
                "display:flex",
                "align-items:center",
                "justify-content:space-between",
                "padding:8px 12px",
                "background:#F8FAFC",
                "border-bottom:1px solid #E2E8F0",
                "cursor:grab",
                "user-select:none",
                "flex:0 0 auto"
            ].join(";");

            const title = doc.createElement("span");
            title.textContent = "Desmos Graphing Calculator (drag here)";
            title.style.cssText = "font-size:13px;font-weight:700;color:#0F172A;pointer-events:none;";

            const actions = doc.createElement("div");
            actions.style.cssText = "display:flex;align-items:center;gap:10px;";

            const ext = doc.createElement("a");
            ext.id = "easyap-desmos-ext";
            ext.href = "{safe_url}";
            ext.target = "_blank";
            ext.rel = "noopener noreferrer";
            ext.textContent = "New tab ↗";
            ext.style.cssText = "font-size:12px;font-weight:600;color:#2563EB;text-decoration:none;";

            const closeBtn = doc.createElement("button");
            closeBtn.id = "easyap-desmos-close";
            closeBtn.type = "button";
            closeBtn.textContent = "Hide";
            closeBtn.style.cssText = [
                "border:1px solid #CBD5E1",
                "background:#FFFFFF",
                "color:#334155",
                "border-radius:6px",
                "padding:2px 8px",
                "font-size:12px",
                "font-weight:600",
                "cursor:pointer"
            ].join(";");

            const frame = doc.createElement("iframe");
            frame.id = "easyap-desmos-frame";
            frame.src = "{safe_url}";
            frame.title = "Desmos Graphing Calculator";
            frame.style.cssText = "width:100%;height:100%;border:0;flex:1 1 auto;";

            const grip = doc.createElement("div");
            grip.id = "easyap-desmos-grip";
            grip.title = "Drag to resize";
            grip.style.cssText = [
                "position:absolute",
                "right:0",
                "bottom:0",
                "width:18px",
                "height:18px",
                "cursor:nwse-resize",
                "background:linear-gradient(135deg,transparent 50%,#94A3B8 50%)",
                "opacity:0.75",
                "z-index:2"
            ].join(";");

            actions.appendChild(ext);
            actions.appendChild(closeBtn);
            bar.appendChild(title);
            bar.appendChild(actions);
            win.appendChild(bar);
            win.appendChild(frame);
            win.appendChild(grip);
            doc.body.appendChild(win);
        }})();
        </script>
        """,
        height=0,
    )
