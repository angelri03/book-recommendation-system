"""Prepare and execute the canonical unified IDP3 model."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "idp" / "bookwise_complete.txt"
CONTENT_TAG_IDS = {"Violence": "ViolenceTag", "StrongLanguage": "StrongLanguageTag", "Horror": "HorrorTag"}


def _assignment(name: str, values: list[str]) -> tuple[str, str]:
    text = "; ".join(values)
    return name, "{" + text + "}"


def runnable_model(profile: dict) -> str:
    """Return a unified IDP structure with this user's facts substituted."""
    text = MODEL.read_text(encoding="utf-8")
    user = profile.get("user", "User1")
    text = re.sub(r"(?m)^    User = \{[^}]*\}$", f"    User = {{{user}}}", text, count=1)
    relations = {
        "LikesGenre": [f"({user},{x})" for x in profile.get("genres", [])],
        "PrimaryGenre": [f"({user},{profile['primary_genre']})"] if profile.get("primary_genre") else [],
        "LikesInterest": [f"({user},{x})" for x in profile.get("interests", [])],
        "PrefersAuthor": [f"({user},{x})" for x in profile.get("authors", [])],
        "PrefersLanguage": [f"({user},{x})" for x in profile.get("languages", [])],
        "ReadingLevelOf": [f"({user},{profile['reading_level']})"] if profile.get("reading_level") else [],
        "PrefersLength": [f"({user},{x})" for x in profile.get("lengths", [])],
        "PrefersFormat": [f"({user},{x})" for x in profile.get("formats", [])],
        "RejectsContent": [f"({user},{CONTENT_TAG_IDS[x]})" for x in profile.get("rejected_content", [])],
        "HasRead": [f"({user},{x})" for x in profile.get("read_books", [])],
        "DislikesBook": [f"({user},{x})" for x in profile.get("disliked_books", [])],
        "DislikesGenre": [f"({user},{x})" for x in profile.get("disliked_genres", [])],
        "ExcludesAuthor": [f"({user},{x})" for x in profile.get("excluded_authors", [])],
        "MandatoryCriterion": [f"({user},{x})" for x in profile.get("mandatory", [])],
    }
    text = re.sub(r"(?m)^    UserAgeGroup = \{[^}]*\}$", f"    UserAgeGroup = {{({user},{profile['age_group']})}}", text, count=1)
    for relation, facts in relations.items():
        pattern = rf"(?m)^    {relation} = \{{[^\n]*\}}$"
        text, count = re.subn(pattern, f"    {relation} = {{{'; '.join(facts)}}}", text, count=1)
        if count != 1:
            raise ValueError(f"Could not find a unique input assignment for {relation} in the unified model")
    return text


def run_idp(profile: dict) -> tuple[str | None, str | None]:
    """Run IDP3 on a temporary profile-specific model; return output or a clear error."""
    executable = shutil.which("idp") or shutil.which("IDP")
    if not executable:
        return None, "IDP3 executable was not found on PATH. Install IDP 3, then run: idp idp/bookwise_complete.txt"
    try:
        with tempfile.TemporaryDirectory(prefix="bookwise_idp_") as tmp:
            path = Path(tmp) / "bookwise_run.txt"
            path.write_text(runnable_model(profile), encoding="utf-8")
            completed = subprocess.run([executable, str(path)], cwd=ROOT, capture_output=True, text=True, timeout=120)
        output = (completed.stdout or "") + ("\n" + completed.stderr if completed.stderr else "")
        if completed.returncode:
            return None, f"IDP3 exited with status {completed.returncode}.\n{output.strip()}"
        return output, None
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"Could not complete the IDP3 run: {exc}"
