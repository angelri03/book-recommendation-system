"""BookWise — whole project

Run from the project root:
    python -m streamlit run app/bookwise_app.py
"""

import json
from pathlib import Path

import streamlit as st

from preferences import (
    BROAD_INTERESTS,
    USER_ID,
    facts_text,
    idp_facts as preference_facts,
    load_books,
    options,
    runnable_idp,
)

ROOT = Path(__file__).resolve().parent.parent
IDP_DIR = ROOT / "idp"
OUTPUT_DIR = ROOT / "output"

LANGUAGES = ["English", "French", "German", "Hindi"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
LENGTHS = ["Short", "Medium", "Long"]
FORMATS = ["Print", "Ebook", "Audiobook"]
CONTENT_TAGS = {"Violence": "Violence", "Strong language": "StrongLanguage", "Horror": "Horror"}
AGE_GROUPS = {"Under 12": "Under12", "12–15": "To15", "16–17": "To17", "18+": "Adult18Plus"}

NO_PREFERENCE = "No preference"
NO_PRIMARY = "No primary genre"


def suitability_facts(prefs: dict, user_id: str = USER_ID) -> dict[str, list[str]]:
    level = prefs["reading_level"]
    return {
        "PrefersLanguage": [f"({user_id},{v})" for v in prefs["languages"]],
        "ReadingLevelOf": [f"({user_id},{level})"] if level else [],
        "PrefersLength": [f"({user_id},{v})" for v in prefs["lengths"]],
        "PrefersFormat": [f"({user_id},{v})" for v in prefs["formats"]],
        "UserAgeGroup": [f"({user_id},{prefs['age_group']})"],
        "RejectsContent": [f"({user_id},{v})" for v in prefs["rejected_content"]],
    }


def preferences_tab(books: list[dict]) -> None:
    genres = options(books, "genres")
    interests = options(books, "interests", BROAD_INTERESTS)
    authors = options(books, "authors")

    st.caption("Every field is optional except age group. A blank field never excludes a book.")

    with st.form("bookwise_form"):
        left, right = st.columns(2, gap="large")

        with left:
            st.subheader("What you like")
            st.caption("Rules 1–12 · genres, interests, authors")
            chosen_genres = st.multiselect(
                "Preferred genres",
                genres,
                help="A book matches if it has any of these genres. "
                "Leave empty to accept every genre.",
            )
            primary = st.selectbox(
                "Primary genre",
                [NO_PRIMARY] + genres,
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

        with right:
            st.subheader("What suits you")
            st.caption("Rules 13–24 · language, level, length, format, restrictions")
            languages = st.multiselect("Preferred languages", LANGUAGES)
            level = st.selectbox("Reading level", [NO_PREFERENCE] + LEVELS)
            lengths = st.multiselect("Preferred book length", LENGTHS)
            formats = st.multiselect("Preferred formats", FORMATS)
            age_label = st.selectbox("Age group", list(AGE_GROUPS), index=len(AGE_GROUPS) - 1)
            rejected = st.multiselect(
                "Content to exclude",
                list(CONTENT_TAGS),
                help="A book with any selected content tag is excluded.",
            )

        submitted = st.form_submit_button("Create IDP input facts", type="primary")

    if not submitted:
        return

    primary_genre = None if primary == NO_PRIMARY else primary
    if primary_genre and primary_genre not in chosen_genres:
        st.error("The primary genre must also be selected as a preferred genre.")
        return

    pref_input = {
        "genres": chosen_genres,
        "primary_genre": primary_genre,
        "interests": chosen_interests,
        "authors": chosen_authors,
    }
    suit_input = {
        "languages": languages,
        "reading_level": None if level == NO_PREFERENCE else level,
        "lengths": lengths,
        "formats": formats,
        "age_group": AGE_GROUPS[age_label],
        "rejected_content": [CONTENT_TAGS[c] for c in rejected],
    }
    pref_relations = preference_facts(pref_input)
    suit_relations = suitability_facts(suit_input)

    st.session_state["bookwise_preferences"] = pref_input
    st.session_state["bookwise_suitability_preferences"] = suit_input

    st.success("Input facts prepared. Run the IDP files below to get the matches.")

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown("**Rules 1–12** · `idp/rules_angel.txt`")
        st.code(facts_text(pref_relations), language="text")
        st.download_button(
            "Download runnable IDP file (rules 1–12)",
            data=runnable_idp((IDP_DIR / "rules_angel.txt").read_text(encoding="utf-8"), pref_relations),
            file_name="bookwise_rules_1_12_run.txt",
            mime="text/plain",
            width="stretch",
        )
    with col_b:
        st.markdown("**Rules 13–24** · `idp/rules_kabir.txt`")
        st.code(facts_text(suit_relations), language="text")
        st.download_button(
            "Download runnable IDP file (rules 13–24)",
            data=runnable_idp((IDP_DIR / "rules_kabir.txt").read_text(encoding="utf-8"), suit_relations),
            file_name="bookwise_rules_13_24_run.txt",
            mime="text/plain",
            width="stretch",
        )

    st.download_button(
        "Download all preferences as JSON",
        data=json.dumps({"user": USER_ID, "preferences": pref_input, "suitability": suit_input}, indent=2),
        file_name="bookwise_user_profile.json",
        mime="application/json",
    )


def catalogue_tab(books: list[dict]) -> None:
    st.caption(f"{len(books)} books from `database/books_*.json`.")
    rows = [
        {
            "ID": b["book_id"],
            "Title": b["title"],
            "Authors": ", ".join(b["authors"]),
            "Genres": ", ".join(b["genres"]),
            "Interests": ", ".join(b["interests"]),
            "Languages": ", ".join(b["languages"]),
            "Level": b["reading_level"],
            "Length": b["length"],
            "Age": b["age_suitability"],
            "Content tags": ", ".join(b["content_tags"]),
            "Formats": ", ".join(b["formats"]),
        }
        for b in sorted(books, key=lambda b: b["book_id"])
    ]
    query = st.text_input("Search", placeholder="Title, author, genre, topic…")
    if query:
        q = query.lower()
        rows = [r for r in rows if any(q in str(v).lower() for v in r.values())]
    st.dataframe(rows, hide_index=True, width="stretch")


def output_tab() -> None:
    files = sorted(OUTPUT_DIR.glob("*.txt"))
    if not files:
        st.info("No saved IDP output in `output/` yet.")
        return
    st.caption("IDP runs saved in `output/` for the test scenarios.")
    chosen = st.selectbox("Output file", files, format_func=lambda p: p.name)
    st.code(chosen.read_text(encoding="utf-8"), language="text")


def main() -> None:
    st.set_page_config(page_title="BookWise", page_icon="📚", layout="wide")
    st.title("📚 BookWise")
    st.caption("Book recommendation expert system · input facts for the IDP models")

    books = load_books()
    tab_prefs, tab_books, tab_output = st.tabs(["Your preferences", "Book catalogue", "Saved IDP output"])
    with tab_prefs:
        preferences_tab(books)
    with tab_books:
        catalogue_tab(books)
    with tab_output:
        output_tab()


main()
