"""BookWise preference input form (genres, interests, authors) and IDP fact formatter.

This module collects facts only. Genre, interest and author matching (rules 1-12) are defined in ``idp/rules_angel.txt`` and are not calculated in Python.
"""

import json
import re
import unicodedata
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATABASE_DIR = ROOT / "database"
IDP_TEMPLATE = ROOT / "idp" / "rules_angel.txt"
USER_ID = "User1"

BROAD_INTERESTS = ["Technology", "Education", "Mental Health", "Self-discovery"]


def idp_id(label: str) -> str:
    ascii_label = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode()
    parts = re.split(r"[^A-Za-z0-9]+", ascii_label)
    return "".join(part[0].upper() + part[1:] for part in parts if part)


def load_books() -> list[dict]:
    books: list[dict] = []
    for path in sorted(DATABASE_DIR.glob("books_*.json")):
        books.extend(json.loads(path.read_text(encoding="utf-8")))
    return books


def options(books: list[dict], field: str, extra: list[str] | None = None) -> list[str]:
    values = {
        value
        for book in books
        for value in (book[field] if isinstance(book[field], list) else [book[field]])
        if value is not None
    }
    values.update(extra or [])
    return sorted(values)


def idp_facts(preferences: dict[str, object], user_id: str = USER_ID) -> dict[str, list[str]]:
    primary = preferences["primary_genre"]
    return {
        "LikesGenre": [f"({user_id},{idp_id(g)})" for g in preferences["genres"]],
        "PrimaryGenre": [f"({user_id},{idp_id(primary)})"] if primary else [],
        "LikesInterest": [f"({user_id},{idp_id(i)})" for i in preferences["interests"]],
        "PrefersAuthor": [f"({user_id},{idp_id(a)})" for a in preferences["authors"]],
    }


def facts_text(relations: dict[str, list[str]]) -> str:
    return "\n".join(f"{name} = {{{'; '.join(tuples)}}}" for name, tuples in relations.items())


def runnable_idp(template: str, relations: dict[str, list[str]], user_id: str = USER_ID) -> str:
    text = re.sub(r"(\n\s*User\s*=\s*)\{[^}]*\}", rf"\1{{{user_id}}}", template, count=1)
    for name, tuples in relations.items():
        text = re.sub(
            rf"(\n\s*{name}\s*=\s*)\{{[^}}]*\}}",
            lambda m: m.group(1) + "{" + "; ".join(tuples) + "}",
            text,
            count=1,
        )
    return text


def render() -> None:
    books = load_books()
    genres = options(books, "genres")
    interests = options(books, "interests", BROAD_INTERESTS)
    authors = options(books, "authors")

    st.subheader("Genres, interests and authors")
    st.caption("Leave a field empty if you have no preference.")

    with st.form("preferences_form"):
        chosen_genres = st.multiselect(
            "Preferred genres",
            genres,
            help="A book matches if it has any of these genres. "
            "Leave empty to accept every genre.",
        )
        primary = st.selectbox(
            "Primary genre (optional, must be one of the preferred genres)",
            ["No primary genre"] + genres,
            help="Optional. Must also be one of your preferred genres.",
        )
        chosen_interests = st.multiselect(
            "Interests / topics",
            interests,
            help="Broad interests (Technology, Education, Mental Health, Self-discovery) "
            "also match related topics.",
        )
        chosen_authors = st.multiselect(
            "Preferred authors",
            authors,
            help="A book matches if any of its authors is selected.",
        )
        submitted = st.form_submit_button("Create IDP input facts")

    if not submitted:
        return

    primary_genre = None if primary == "No primary genre" else primary
    if primary_genre and primary_genre not in chosen_genres:
        st.error("The primary genre must also be selected as a preferred genre.")
        return

    preferences = {
        "genres": chosen_genres,
        "primary_genre": primary_genre,
        "interests": chosen_interests,
        "authors": chosen_authors,
    }
    relations = idp_facts(preferences)
    facts = facts_text(relations)
    st.session_state["bookwise_preferences"] = preferences
    st.session_state["bookwise_preference_facts"] = relations

    st.success("Input facts prepared. The IDP theory performs the genre, interest and author matching.")
    st.code(facts, language="text")
    st.download_button(
        "Download runnable IDP file",
        data=runnable_idp(IDP_TEMPLATE.read_text(encoding="utf-8"), relations),
        file_name="bookwise_preferences_run.txt",
        mime="text/plain",
    )
    st.download_button(
        "Download preferences as JSON",
        data=json.dumps(preferences, indent=2),
        file_name="bookwise_preferences.json",
        mime="application/json",
    )


if __name__ == "__main__":
    st.set_page_config(page_title="BookWise — Preferences", page_icon="📚")
    st.title("BookWise — Reading preferences")
    render()
