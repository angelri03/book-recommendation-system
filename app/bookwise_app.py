"""BookWise interactive Streamlit front end for the unified IDP3 model.

Run from the repository root: ``python -m streamlit run app/bookwise_app.py``.
Recommendations are displayed only when produced by the IDP3 executable.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from idp_runner import run_idp, runnable_model  # noqa: E402
from preferences import BROAD_INTERESTS, idp_id, load_books, options  # noqa: E402
from results import CRITERIA, render_idp_results  # noqa: E402

AGE_GROUPS = {"Under 12": "Under12", "12–15": "To15", "16–17": "To17", "18+": "Adult18Plus"}
CONTENT_LABELS = {"Violence": "Violence", "Strong language": "StrongLanguage", "Horror": "Horror"}
OUTPUT = ROOT / "output" / "idp_output_complete.txt"


def main() -> None:
    st.set_page_config(page_title="BookWise", page_icon="📚", layout="wide")
    st.title("📚 BookWise")
    st.caption("A knowledge-based book recommendation system · integrated IDP3 rules 1–36")
    books = load_books()
    ids = [b["book_id"] for b in books]
    if len(ids) != len(set(ids)):
        st.error("The catalog contains duplicate book IDs. Resolve the duplicate IDs before running recommendations.")
        return
    genres = options(books, "genres")
    interests = options(books, "interests", BROAD_INTERESTS)
    authors = options(books, "authors")
    labels = {b["book_id"]: f"{b['book_id']} — {b['title']}" for b in books}

    with st.form("bookwise_profile"):
        left, middle, right = st.columns(3, gap="large")
        with left:
            st.subheader("Preferences")
            chosen_genres = st.multiselect("Genres", genres)
            primary = st.selectbox("Primary genre (optional)", ["None"] + genres)
            chosen_interests = st.multiselect("Interests and topics", interests)
            chosen_authors = st.multiselect("Preferred authors", authors)
            languages = st.multiselect("Preferred languages", options(books, "languages"))
        with middle:
            st.subheader("Reading profile")
            level = st.selectbox("Reading level", ["No preference"] + options(books, "reading_level"))
            lengths = st.multiselect("Preferred length", options(books, "length"))
            formats = st.multiselect("Preferred formats", options(books, "formats"))
            age_label = st.selectbox("Age group", list(AGE_GROUPS), index=3)
            rejected = st.multiselect("Exclude content", list(CONTENT_LABELS))
        with right:
            st.subheader("Additional constraints")
            read_books = st.multiselect("Already read", list(labels), format_func=labels.get)
            disliked_books = st.multiselect("Disliked books", list(labels), format_func=labels.get)
            disliked_genres = st.multiselect("Disliked genres", genres)
            excluded_authors = st.multiselect("Exclude authors", authors)
            mandatory = st.multiselect("Mandatory matching criteria", list(CRITERIA))
        submitted = st.form_submit_button("Find recommendations", type="primary", use_container_width=True)

    if not submitted:
        st.info("Choose any preferences and constraints, then run the unified IDP3 model.")
        with st.expander("How the rules work"):
            st.markdown("**Rules 1–12 · Angel:** genres, interests, authors, primary genres, and blank genre handling.\n\n"
                        "**Rules 13–24 · Kabir:** language, level, length, format, age suitability, and rejected content.\n\n"
                        "**Rules 25–36 · Arjun:** hard exclusions, mandatory criteria, match thresholds, recommendation tiers, and explanations.")
        return

    primary_genre = None if primary == "None" else idp_id(primary)
    if primary_genre and primary not in chosen_genres:
        st.error("The primary genre must also be selected under Genres.")
        return
    profile = {
        "user": "User1",
        "genres": [idp_id(x) for x in chosen_genres],
        "primary_genre": primary_genre,
        "interests": [idp_id(x) for x in chosen_interests],
        "authors": [idp_id(x) for x in chosen_authors],
        "languages": [idp_id(x) for x in languages],
        "reading_level": None if level == "No preference" else idp_id(level),
        "lengths": [idp_id(x) for x in lengths],
        "formats": [idp_id(x) for x in formats],
        "age_group": AGE_GROUPS[age_label],
        "rejected_content": [CONTENT_LABELS[x] for x in rejected],
        "read_books": read_books,
        "disliked_books": disliked_books,
        "disliked_genres": [idp_id(x) for x in disliked_genres],
        "excluded_authors": [idp_id(x) for x in excluded_authors],
        "mandatory": [CRITERIA[x] for x in mandatory],
    }
    st.session_state["bookwise_profile"] = profile
    with st.spinner("Running the integrated IDP3 theory…"):
        output, error = run_idp(profile)
    if error:
        st.error(error)
        st.caption("No fallback recommendation logic is used. Install IDP3, then launch the app again.")
        st.download_button("Download this profile-specific IDP input", runnable_model(profile), "bookwise_run.txt", "text/plain")
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(output or "", encoding="utf-8")
    st.success("Recommendations below were derived by the unified IDP3 model.")
    render_idp_results(output or "", books)
    with st.expander("Inspect IDP3 output"):
        st.code(output or "", language="text")
    st.download_button("Download IDP3 output", output or "", "idp_output_complete.txt", "text/plain")
    st.download_button("Download preference profile", json.dumps(profile, indent=2), "bookwise_profile.json", "application/json")


if __name__ == "__main__":
    main()
