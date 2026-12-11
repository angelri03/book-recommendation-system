"""BookWise suitability input form and IDP fact formatter.

This module collects facts only. Matching and exclusion are defined in
``idp/rules_kabir.txt`` and are not calculated in Python.
"""

import json

import streamlit as st


LANGUAGES = ["English", "French", "German", "Hindi"]
LEVELS = ["Beginner", "Intermediate", "Advanced"]
LENGTHS = ["Short", "Medium", "Long"]
FORMATS = ["Print", "Ebook", "Audiobook"]
CONTENT_TAGS = ["Violence", "StrongLanguage", "Horror"]
AGE_GROUPS = ["Under12", "12To15", "16To17", "Adult18Plus"]
USER_ID = "User1"


def idp_facts(preferences: dict[str, object]) -> str:
    """Format selections as IDP structure assignments for the shared model."""
    relations: dict[str, list[str]] = {
        "PrefersLanguage": [f"({USER_ID},{value})" for value in preferences["preferred_languages"]],
        "PrefersLength": [f"({USER_ID},{value})" for value in preferences["preferred_lengths"]],
        "PrefersFormat": [f"({USER_ID},{value})" for value in preferences["preferred_formats"]],
        "RejectsContent": [f"({USER_ID},{value})" for value in preferences["rejected_content"]],
    }

    level = preferences["reading_level"]
    if level:
        relations["ReadingLevelOf"] = [f"({USER_ID},{level})"]
    else:
        relations["ReadingLevelOf"] = []
    relations["UserAgeGroup"] = [f"({USER_ID},{preferences['age_group']})"]

    return "\n".join(
        f"{name}={{{';'.join(tuples)}}}"
        for name, tuples in relations.items()
    )


st.set_page_config(page_title="BookWise — Suitability", page_icon="📚")
st.title("BookWise — Suitability preferences")
st.caption("Collects suitability facts for the shared IDP model; it does not rank or recommend books.")

with st.form("suitability_form"):
    st.subheader("Reading preferences")
    languages = st.multiselect("Preferred languages", LANGUAGES)
    level = st.selectbox("Reading level", ["No preference"] + LEVELS)
    lengths = st.multiselect("Preferred book length", LENGTHS)
    formats = st.multiselect("Preferred formats", FORMATS)

    st.subheader("Suitability and restrictions")
    age_group = st.selectbox("User age group", AGE_GROUPS)
    rejected_content = st.multiselect(
        "Content to exclude",
        CONTENT_TAGS,
        help="A book with any selected content tag is excluded by the IDP rules.",
    )
    submitted = st.form_submit_button("Create IDP input facts")

if submitted:
    preferences = {
        "preferred_languages": languages,
        "reading_level": None if level == "No preference" else level,
        "preferred_lengths": lengths,
        "preferred_formats": formats,
        "age_group": age_group,
        "rejected_content": rejected_content,
    }
    facts = idp_facts(preferences)
    st.session_state["bookwise_suitability_preferences"] = preferences
    st.success("Input facts prepared. The IDP theory performs the matching and exclusion reasoning.")
    st.code(facts, language="text")
    st.download_button(
        "Download IDP facts",
        data=facts,
        file_name="bookwise_suitability_facts.txt",
        mime="text/plain",
    )
    st.download_button(
        "Download preferences as JSON",
        data=json.dumps(preferences, indent=2),
        file_name="bookwise_suitability_preferences.json",
        mime="application/json",
    )

st.info(
    "Replace the profile assignments in structure S in idp/rules_kabir.txt. "
    "Available relation names include PrefersLanguage, ReadingLevelOf, "
    "PrefersLength, PrefersFormat, UserAgeGroup and RejectsContent."
)
