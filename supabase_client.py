"""Supabase auth, persistence, and Eastern-time helpers for EasyAP."""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import pytz
import streamlit as st
from dotenv import load_dotenv
from supabase import Client, ClientOptions, create_client

from scoring import (
    DEFAULT_RATING,
    DEFAULT_RD,
    clamp_elapsed_seconds,
    update_rating,
)

load_dotenv()

EASTERN_TZ = pytz.timezone("America/New_York")
_SUPABASE_URL_KEYS = ("SUPABASE_URL", "SUPABASE_PROJECT_URL")
_SUPABASE_KEY_KEYS = ("SUPABASE_ANON_KEY", "SUPABASE_KEY")


@dataclass(frozen=True)
class AuthResult:
    """Outcome of a Supabase Auth operation."""

    ok: bool
    user_id: str | None = None
    email: str | None = None
    access_token: str | None = None
    refresh_token: str | None = None
    needs_email_confirmation: bool = False
    error: str | None = None


def now_utc() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(UTC)


def parse_utc(value: Any) -> datetime | None:
    """Parse an ISO timestamp or datetime into timezone-aware UTC."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        parsed = value
    else:
        normalized = str(value).strip()
        if normalized.endswith("Z"):
            normalized = normalized[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(normalized)
        except ValueError:
            return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def to_eastern(value: Any) -> datetime | None:
    """Convert a UTC timestamp to America/New_York."""
    parsed = parse_utc(value)
    return parsed.astimezone(EASTERN_TZ) if parsed else None


def format_eastern(value: Any, fmt: str = "%b %d, %Y %I:%M %p %Z") -> str:
    """Format a UTC timestamp in Eastern Time or return a neutral placeholder."""
    converted = to_eastern(value)
    return converted.strftime(fmt) if converted else "No attempts yet"


def _read_secret(keys: tuple[str, ...]) -> str:
    for key in keys:
        try:
            if key in st.secrets:
                value = str(st.secrets[key]).strip()
                if value:
                    return value
        except Exception:  # noqa: BLE001, S110
            pass
        value = os.getenv(key, "").strip()
        if value:
            return value
    return ""


def credentials() -> tuple[str, str]:
    """Return the Supabase URL and anon key from Streamlit secrets or .env."""
    return _read_secret(_SUPABASE_URL_KEYS), _read_secret(_SUPABASE_KEY_KEYS)


def create_supabase_client(
    url: str,
    anon_key: str,
    access_token: str | None = None,
    refresh_token: str | None = None,
) -> Client:
    """Build a stateless per-session Supabase client for Streamlit reruns."""
    options = ClientOptions(auto_refresh_token=False, persist_session=False)
    if access_token and not refresh_token:
        options.headers["Authorization"] = f"Bearer {access_token}"
    client = create_client(url, anon_key, options=options)
    if access_token and refresh_token:
        client.auth.set_session(access_token, refresh_token)
    elif access_token:
        client.postgrest.auth(access_token)
    return client


class EasyAPDB:
    """Supabase authentication and persistence boundary for EasyAP."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def sign_up(
        self,
        email: str,
        password: str,
        selected_course_slug: str | None = None,
    ) -> AuthResult:
        clean_email = email.strip()
        if not clean_email or "@" not in clean_email:
            return AuthResult(ok=False, error="Enter a valid email address.")
        if len(password) < 8:
            return AuthResult(ok=False, error="Password must be at least 8 characters.")

        metadata: dict[str, Any] = {}
        if selected_course_slug:
            metadata["selected_course_slug"] = selected_course_slug

        try:
            response = self.client.auth.sign_up(
                {
                    "email": clean_email,
                    "password": password,
                    "options": {"data": metadata},
                }
            )
        except Exception:  # noqa: BLE001
            return AuthResult(
                ok=False,
                error="Unable to create the account. Verify the email and try again.",
            )

        user = getattr(response, "user", None)
        session = getattr(response, "session", None)
        if user is None:
            return AuthResult(ok=False, error="Unable to create the account.")

        return AuthResult(
            ok=True,
            user_id=user.id,
            email=getattr(user, "email", clean_email) or clean_email,
            access_token=getattr(session, "access_token", None) if session else None,
            refresh_token=getattr(session, "refresh_token", None) if session else None,
            needs_email_confirmation=session is None,
        )

    def sign_in(self, email: str, password: str) -> AuthResult:
        clean_email = email.strip()
        if not clean_email or not password:
            return AuthResult(ok=False, error="Invalid email or password.")

        try:
            response = self.client.auth.sign_in_with_password(
                {"email": clean_email, "password": password}
            )
        except Exception:  # noqa: BLE001
            return AuthResult(ok=False, error="Invalid email or password.")

        user = getattr(response, "user", None)
        session = getattr(response, "session", None)
        if user is None or session is None:
            return AuthResult(ok=False, error="Invalid email or password.")

        return AuthResult(
            ok=True,
            user_id=user.id,
            email=getattr(user, "email", clean_email) or clean_email,
            access_token=session.access_token,
            refresh_token=session.refresh_token,
        )

    def sign_out(self) -> None:
        try:
            self.client.auth.sign_out()
        except Exception:  # noqa: BLE001
            return

    def get_profile(self, user_id: str) -> dict[str, Any]:
        response = (
            self.client.table("profiles")
            .select("*")
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )
        rows = response.data or []
        if rows:
            return dict(rows[0])
        try:
            self.client.table("profiles").insert({"user_id": user_id}).execute()
        except Exception:  # noqa: BLE001, S110
            pass
        return {"user_id": user_id, "selected_course_slug": None}

    def set_selected_course(self, user_id: str, course_slug: str) -> None:
        (
            self.client.table("profiles")
            .upsert(
                {"user_id": user_id, "selected_course_slug": course_slug},
                on_conflict="user_id",
            )
            .execute()
        )

    def list_courses(self) -> list[dict[str, Any]]:
        response = (
            self.client.table("courses")
            .select("*")
            .order("category")
            .order("title")
            .execute()
        )
        return [dict(row) for row in (response.data or [])]

    def list_questions(
        self,
        course_slug: str,
        unit_number: int | None = None,
        limit: int = 500,
    ) -> list[dict[str, Any]]:
        query = (
            self.client.table("questions")
            .select("*")
            .eq("course_slug", course_slug)
            .eq("status", "active")
        )
        if unit_number is not None:
            query = query.eq("unit_number", unit_number)
        response = (
            query.order("unit_number")
            .order("elo_rating")
            .limit(limit)
            .execute()
        )
        return [dict(row) for row in (response.data or [])]

    def get_course_progress(self, user_id: str, course_slug: str) -> dict[str, Any]:
        response = (
            self.client.table("user_progress")
            .select("*")
            .eq("user_id", user_id)
            .eq("course_slug", course_slug)
            .limit(1)
            .execute()
        )
        rows = response.data or []
        if rows:
            return dict(rows[0])
        return {
            "user_id": user_id,
            "course_slug": course_slug,
            "rating": DEFAULT_RATING,
            "rd": DEFAULT_RD,
            "attempts_count": 0,
            "correct_count": 0,
            "current_streak": 0,
            "best_streak": 0,
            "last_attempt_at": None,
        }

    def list_attempts(
        self,
        user_id: str,
        course_slug: str,
        limit: int = 300,
    ) -> list[dict[str, Any]]:
        response = (
            self.client.table("attempts")
            .select(
                "id, question_id, course_slug, selected_answer, is_correct, "
                "elapsed_seconds, created_at, questions(unit_number, topic_tag, question_type)"
            )
            .eq("user_id", user_id)
            .eq("course_slug", course_slug)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return [dict(row) for row in (response.data or [])]

    def list_mastered_question_ids(self, user_id: str, course_slug: str) -> set[str]:
        """Return all question IDs the user has answered correctly in this course."""
        response = (
            self.client.table("attempts")
            .select("question_id")
            .eq("user_id", user_id)
            .eq("course_slug", course_slug)
            .eq("is_correct", True)
            .execute()
        )
        return {str(row["question_id"]) for row in (response.data or []) if row.get("question_id")}

    def record_attempt(
        self,
        user_id: str,
        question: dict[str, Any],
        selected_answer: str,
        is_correct: bool,
        elapsed_seconds: float,
    ) -> dict[str, Any]:
        course_slug = str(question.get("course_slug") or "")
        if not course_slug or not question.get("id"):
            raise ValueError("Attempt requires a seeded question with a course.")

        progress = self.get_course_progress(user_id, course_slug)
        rating, rd = update_rating(
            float(progress.get("rating") or DEFAULT_RATING),
            float(progress.get("rd") or DEFAULT_RD),
            float(question.get("elo_rating") or DEFAULT_RATING),
            bool(is_correct),
            elapsed_seconds,
        )
        attempts_count = int(progress.get("attempts_count") or 0) + 1
        correct_count = int(progress.get("correct_count") or 0) + int(bool(is_correct))
        current_streak = int(progress.get("current_streak") or 0) + 1 if is_correct else 0
        best_streak = max(int(progress.get("best_streak") or 0), current_streak)
        timestamp = now_utc().isoformat()

        attempt_row = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "course_slug": course_slug,
            "question_id": question["id"],
            "selected_answer": str(selected_answer),
            "is_correct": bool(is_correct),
            "elapsed_seconds": clamp_elapsed_seconds(elapsed_seconds),
            "created_at": timestamp,
        }
        # shortcut: two-step write without DB transaction; replace with a Supabase RPC if concurrent tabs or partial writes appear.
        self.client.table("attempts").insert(attempt_row).execute()

        progress_row = {
            "user_id": user_id,
            "course_slug": course_slug,
            "rating": rating,
            "rd": rd,
            "attempts_count": attempts_count,
            "correct_count": correct_count,
            "current_streak": current_streak,
            "best_streak": best_streak,
            "last_attempt_at": timestamp,
            "updated_at": timestamp,
        }
        (
            self.client.table("user_progress")
            .upsert(progress_row, on_conflict="user_id,course_slug")
            .execute()
        )
        return progress_row


@st.cache_resource(show_spinner=False)
def get_auth_db(url: str, anon_key: str) -> EasyAPDB:
    """Return a cached anon client for sign-in and sign-up."""
    return EasyAPDB(create_supabase_client(url, anon_key))


def get_db() -> EasyAPDB | None:
    """Return a per-session authenticated database client, or None without credentials."""
    url, anon_key = credentials()
    if not url or not anon_key:
        return None

    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")
    cache_key = (url, anon_key, access_token, refresh_token)
    cached = st.session_state.get("_db_cache")
    if (
        isinstance(cached, tuple)
        and len(cached) == 2
        and cached[0] == cache_key
        and isinstance(cached[1], EasyAPDB)
    ):
        return cached[1]

    try:
        client = create_supabase_client(
            url,
            anon_key,
            access_token=access_token,
            refresh_token=refresh_token,
        )
    except Exception:  # noqa: BLE001
        return None

    # Persist refreshed tokens when set_session rotated an expired JWT.
    if access_token and refresh_token:
        try:
            session = client.auth.get_session()
        except Exception:  # noqa: BLE001
            session = None
        if session is not None:
            new_access = getattr(session, "access_token", None) or access_token
            new_refresh = getattr(session, "refresh_token", None) or refresh_token
            if (new_access, new_refresh) != (access_token, refresh_token):
                st.session_state["access_token"] = new_access
                st.session_state["refresh_token"] = new_refresh
                cache_key = (url, anon_key, new_access, new_refresh)

    db_obj = EasyAPDB(client)
    st.session_state["_db_cache"] = (cache_key, db_obj)
    return db_obj


def cached_courses(db: EasyAPDB) -> list[dict[str, Any]]:
    """Cache the read-only course catalog in session state."""
    cached = st.session_state.get("_courses_cache")
    if isinstance(cached, list) and cached:
        return cached
    courses = db.list_courses()
    st.session_state["_courses_cache"] = courses
    return courses


def cached_questions(
    db: EasyAPDB,
    course_slug: str,
    unit_number: int | None = None,
) -> list[dict[str, Any]]:
    """Cache non-empty active questions per (course, unit) in session state."""
    cache = st.session_state.setdefault("_questions_cache", {})
    key = (course_slug, unit_number, 3)
    cached = cache.get(key)
    if cached:
        return cached
    questions = db.list_questions(course_slug, unit_number)
    if questions:
        cache[key] = questions
    return questions


def cached_mastered_ids(db: EasyAPDB, user_id: str, course_slug: str) -> set[str]:
    """Cache question IDs answered correctly per course in session state."""
    cache = st.session_state.setdefault("_mastered_cache", {})
    if course_slug not in cache:
        cache[course_slug] = db.list_mastered_question_ids(user_id, course_slug)
    return cache[course_slug]


def current_user() -> dict[str, Any] | None:
    """Return the signed-in user stored in session state."""
    user = st.session_state.get("user")
    return user if isinstance(user, dict) else None


def current_user_id() -> str | None:
    """Return the signed-in user id, if any."""
    user = current_user()
    return str(user["id"]) if user and user.get("id") else None


def clear_session() -> None:
    """Remove authenticated state without touching UI-only preferences."""
    for key in (
        "user",
        "access_token",
        "refresh_token",
        "_db_cache",
        "_courses_cache",
        "_questions_cache",
        "_mastered_cache",
        "_saved_course_slug",
        "selected_course_slug",
        "practice_state",
        "_practice_shuffle_seed",
    ):
        st.session_state.pop(key, None)
