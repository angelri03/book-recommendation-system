"""BookWise exclusions, mandatory criteria, and IDP results/explanations view (Rules 25–36).

This module does NOT compute recommendations in Python. It:
1. Collects exclusion and mandatory-preference inputs and formats them as IDP3 facts.
2. Parses actual IDP3 model output (from ``output/`` or pasted/uploaded text) and displays
   High-Match Recommendations, Alternative Recommendations, Explanations, Excluded books,
   and the No-Recommendation outcome directly from the solver's conclusions.
"""

import json
import re
from pathlib import Path

import streamlit as st

from preferences import (
    USER_ID,
    facts_text,
    idp_id,
    load_books,
    options,
    runnable_idp,
)

ROOT = Path(__file__).resolve().parent.parent
IDP_TEMPLATE = ROOT / "idp" / "rules_arjun.txt"
OUTPUT_DIR = ROOT / "output"

CRITERIA = {
    "Genre": "GenreCrit",
    "Interest / topic": "InterestCrit",
    "Author": "AuthorCrit",
    "Language": "LanguageCrit",
    "Reading level": "LevelCrit",
    "Book length": "LengthCrit",
    "Format": "FormatCrit",
}
CRITERION_LABELS = {v: k for k, v in CRITERIA.items()}

EXCLUSION_PREDICATES = {
    "ExcludedByRead": "Already read (Rule 25)",
    "ExcludedByDislikedBook": "Disliked book (Rule 26)",
    "ExcludedByGenre": "Disliked genre (Rule 27)",
    "ExcludedByAuthor": "Excluded author (Rule 28)",
    "ContentExcluded": "Content restriction (Rule 23)",
}


def exclusion_facts(settings: dict[str, list[str]], user_id: str = USER_ID) -> dict[str, list[str]]:
    return {
        "HasRead": [f"({user_id},{b})" for b in settings["read_books"]],
        "DislikesBook": [f"({user_id},{b})" for b in settings["disliked_books"]],
        "DislikesGenre": [f"({user_id},{idp_id(g)})" for g in settings["disliked_genres"]],
        "ExcludesAuthor": [f"({user_id},{idp_id(a)})" for a in settings["excluded_authors"]],
        "MandatoryCriterion": [f"({user_id},{CRITERIA[c]})" for c in settings["mandatory"]],
    }


def parse_idp_output(text: str) -> dict[str, list[tuple[str, ...]]]:
    """Parse predicate extensions from standard IDP3 ``printmodels`` output."""
    predicates: dict[str, list[tuple[str, ...]]] = {}
    for match in re.finditer(r"^\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*\{([^}]*)\}", text, re.MULTILINE):
        name = match.group(1)
        body = match.group(2).strip()
        if not body or "->" in body:
            continue
        tuples: list[tuple[str, ...]] = []
        for item in body.split(";"):
            item = item.strip()
            if not item:
                continue
            parts = tuple(p.strip().strip('"').strip("'") for p in item.strip("()").split(","))
            tuples.append(parts)
        predicates[name] = tuples
    return predicates


def parse_idp_functions(text: str) -> dict[str, dict[tuple[str, ...], str]]:
    """Parse function mappings (e.g. ``MatchCount``) from IDP3 ``printmodels`` output."""
    functions: dict[str, dict[tuple[str, ...], str]] = {}
    for match in re.finditer(r"^\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*\{([^}]*)\}", text, re.MULTILINE):
        name = match.group(1)
        body = match.group(2).strip()
        if "->" not in body:
            continue
        mapping: dict[tuple[str, ...], str] = {}
        for item in body.split(";"):
            item = item.strip()
            if "->" not in item:
                continue
            lhs, rhs = item.split("->", 1)
            key = tuple(p.strip().strip('"').strip("'") for p in lhs.strip().strip("()").split(","))
            mapping[key] = rhs.strip().strip('"')
        functions[name] = mapping
    return functions


def render_idp_results(idp_text: str, books: list[dict]) -> None:
    """Render recommendations, explanations, exclusions, and no-result state from IDP3 output."""
    preds = parse_idp_output(idp_text)
    funcs = parse_idp_functions(idp_text)
    book_by_id = {b["book_id"]: b for b in books}

    users = sorted({u[0] for u in preds.get("User", [])})
    if not users:
        st.warning("Could not find a `User = { ... }` domain in this IDP3 output.")
        return

    if "Recommended" not in preds and "HighMatchRecommendation" not in preds:
        st.info(
            "This IDP3 output does not contain recommendation predicates (`Recommended`, "
            "`HighMatchRecommendation`, `AlternativeRecommendation`, `NoRecommendation`). "
            "Run `idp/rules_arjun.txt` (or the unified model) and paste/save its output here."
        )
        return

    selected_user = st.selectbox("Inspect IDP conclusions for user", users)

    high_matches = sorted(b for u, b in preds.get("HighMatchRecommendation", []) if u == selected_user)
    alternatives = sorted(b for u, b in preds.get("AlternativeRecommendation", []) if u == selected_user)
    no_rec = any(u[0] == selected_user for u in preds.get("NoRecommendation", []))
    match_counts = funcs.get("MatchCount", {})

    reasons_by_book: dict[str, list[str]] = {}
    for row in preds.get("RecommendationReason", []):
        if len(row) == 3 and row[0] == selected_user:
            _, book_id, crit = row
            reasons_by_book.setdefault(book_id, []).append(CRITERION_LABELS.get(crit, crit))

    if no_rec or (not high_matches and not alternatives):
        st.warning(
            f"**No suitable recommendation found for `{selected_user}`** (Rule 36 — `NoRecommendation({selected_user})`). "
            "No book satisfied all hard constraints, mandatory criteria, and the minimum match threshold."
        )
    else:
        if high_matches:
            st.subheader("High-Match Recommendations (Rule 33)")
            for bid in high_matches:
                book = book_by_id.get(bid, {"title": bid, "authors": [], "genres": []})
                score = match_counts.get((selected_user, bid), "—")
                reasons = ", ".join(sorted(reasons_by_book.get(bid, []))) or "See IDP output"
                with st.container(border=True):
                    st.markdown(f"**{bid} — {book['title']}** (`MatchCount = {score}`)")
                    if book["authors"]:
                        st.caption(f"Author(s): {', '.join(book['authors'])} · Genres: {', '.join(book['genres'])}")
                    st.success(f"**Why recommended (Rule 35):** Matched {reasons}")

        if alternatives:
            st.subheader("Alternative Recommendations (Rule 34)")
            st.caption("No book reached the high-match threshold; showing eligible books meeting the minimum threshold.")
            for bid in alternatives:
                book = book_by_id.get(bid, {"title": bid, "authors": [], "genres": []})
                score = match_counts.get((selected_user, bid), "—")
                reasons = ", ".join(sorted(reasons_by_book.get(bid, []))) or "See IDP output"
                with st.container(border=True):
                    st.markdown(f"**{bid} — {book['title']}** (`MatchCount = {score}`)")
                    if book["authors"]:
                        st.caption(f"Author(s): {', '.join(book['authors'])} · Genres: {', '.join(book['genres'])}")
                    st.info(f"**Why recommended (Rule 35):** Matched {reasons}")

    excluded_books = sorted(b for u, b in preds.get("Excluded", []) if u == selected_user)
    if excluded_books:
        with st.expander(f"Excluded books ({len(excluded_books)})"):
            age_ok = {b for u, b in preds.get("AgeSuitable", []) if u == selected_user}
            rows = []
            for bid in excluded_books:
                why = [
                    label
                    for pred, label in EXCLUSION_PREDICATES.items()
                    if any(r[0] == selected_user and r[1] == bid for r in preds.get(pred, []))
                ]
                if "AgeSuitable" in preds and bid not in age_ok:
                    why.append("Age-unsuitable (Rule 21)")
                book = book_by_id.get(bid, {"title": bid})
                rows.append({"ID": bid, "Title": book["title"], "Exclusion reason(s)": "; ".join(why) or "Excluded"})
            st.dataframe(rows, hide_index=True, width="stretch")


def render() -> None:
    books = load_books()
    book_labels = {b["book_id"]: f"{b['book_id']} — {b['title']}" for b in sorted(books, key=lambda b: b["book_id"])}
    genres = options(books, "genres")
    authors = options(books, "authors")

    st.subheader("Exclusions & mandatory criteria (Rules 25–29)")
    st.caption("Specify books, genres, or authors to exclude, and any preference criteria that must be satisfied.")

    with st.form("exclusions_form"):
        read_books = st.multiselect(
            "Books already read (Rule 25 — hard exclusion)",
            list(book_labels),
            format_func=lambda bid: book_labels[bid],
        )
        disliked_books = st.multiselect(
            "Disliked books (Rule 26)",
            list(book_labels),
            format_func=lambda bid: book_labels[bid],
        )
        disliked_genres = st.multiselect("Disliked genres (Rule 27)", genres)
        excluded_authors = st.multiselect("Excluded authors (Rule 28)", authors)
        mandatory = st.multiselect(
            "Mandatory criteria (Rule 29)",
            list(CRITERIA),
            help="A book that fails any criterion selected here is marked ineligible.",
        )
        submitted = st.form_submit_button("Create IDP exclusion facts", type="primary")

    if submitted:
        settings = {
            "read_books": read_books,
            "disliked_books": disliked_books,
            "disliked_genres": disliked_genres,
            "excluded_authors": excluded_authors,
            "mandatory": mandatory,
        }
        relations = exclusion_facts(settings)
        st.session_state["bookwise_exclusions"] = settings
        st.session_state["bookwise_exclusion_facts"] = relations

        st.success("Exclusion and mandatory-criterion facts prepared for IDP3.")
        st.code(facts_text(relations), language="text")
        if IDP_TEMPLATE.exists():
            st.download_button(
                "Download runnable IDP file (rules 25–36)",
                data=runnable_idp(IDP_TEMPLATE.read_text(encoding="utf-8"), relations),
                file_name="bookwise_rules_25_36_run.txt",
                mime="text/plain",
            )
        st.download_button(
            "Download exclusion settings as JSON",
            data=json.dumps({"user": USER_ID, "exclusions": settings}, indent=2),
            file_name="bookwise_exclusions.json",
            mime="application/json",
        )

    st.divider()
    st.subheader("Recommendation results & explanations (Rules 32–36)")
    st.caption("Load a saved IDP3 output file from `output/` or paste IDP3 output directly to inspect derived recommendations.")

    saved_files = sorted(OUTPUT_DIR.glob("*.txt")) if OUTPUT_DIR.exists() else []
    source = st.radio(
        "IDP3 output source",
        ["Saved file in output/", "Paste IDP3 output"],
        horizontal=True,
    )
    idp_text = ""
    if source == "Saved file in output/":
        if saved_files:
            chosen = st.selectbox("Select output file", saved_files, format_func=lambda p: p.name)
            idp_text = chosen.read_text(encoding="utf-8")
        else:
            st.info("No saved IDP3 output files found in `output/` yet.")
    else:
        idp_text = st.text_area("Paste IDP3 `printmodels` output here", height=200)

    if idp_text.strip():
        render_idp_results(idp_text, books)


if __name__ == "__main__":
    st.set_page_config(page_title="BookWise — Results & Exclusions", page_icon="📚", layout="wide")
    st.title("BookWise — Exclusions, Recommendations & Explanations")
    render()
