# BookWise integration notes

## Unified IDP model

`idp/bookwise_complete.txt` is the canonical model for rules 1–36. The original Angel, Kabir, and Arjun files are retained as independently runnable contributions. The unified structure joins the existing book IDs and draws book facts from all three JSON datasets. Run `python scripts/build_unified_idp.py` after catalog changes to regenerate the IDP facts and the embedded catalog in `demo.html`.

The original modules use the symbol `Horror` both for a genre and for a content tag. Since IDP vocabulary constants share one symbol namespace, content-tag constants in the combined vocabulary have type-specific names (`HorrorTag`, `ViolenceTag`, `StrongLanguageTag`) while preserving the original JSON labels and rule meanings. `ContentExcluded` represents Rule 23’s content and age incompatibility condition; the final `Excluded` definition also incorporates read, disliked-book, disliked-genre, and excluded-author restrictions from Rules 25–28. Thus `Eligible` requires `~Excluded`, mandatory criteria, and age/content suitability. The final recommendation rules only consume eligible books.

Rule 12 is carried forward through `GenreSatisfied` when forming `CriterionMatched(...,GenreCrit)`. A blank genre preference therefore satisfies that preference criterion, as specified by Angel; it does not by itself meet the two-criterion recommendation threshold.

The structure contains a single placeholder user (`User1`) and all 31 books. The Streamlit app substitutes profile facts into a temporary copy and executes `idp` when available. It does not calculate recommendations in Python. If IDP is absent, the app explains that and offers the generated input file.

## IDP execution

From the repository root, install/activate an IDP 3 environment and run:

```sh
idp idp/bookwise_complete.txt
```

The model uses `modelexpand(T, S)` to complete the derived predicates and print the model. This workspace has no `idp` or Docker executable, so the unified model has not been solver-executed here. `output/idp_output_complete.txt` records that limitation and the exact command; it is not represented as solver output. Existing per-member output files are untouched.

## Browser demonstration

`demo.html` embeds the 31 JSON records and reproduces the rule flow in JavaScript for an offline-capable browser demo. It is not a live IDP solver. Its preference evidence, age classes, content tags, thresholds, and exclusions follow the unified model, with the same category meanings. `scripts/build_unified_idp.py` refreshes the embedded catalog from JSON.

Run the lightweight JavaScript/DOM interaction checks from PowerShell with `Get-Content tests/check_demo.js -Raw | node -`. They cover all age groups, the three content exclusions, preference changes, explanatory output, the empty-result message, and reset. This is a scripted DOM harness; it does not replace a visual check in a full browser.

## Streamlit application

Run with `python -m pip install -r requirements.txt` and `python -m streamlit run app/bookwise_app.py`. Preferences and exclusions are collected in one workflow. The app builds a temporary input structure for the canonical IDP file, calls the `idp` command-line executable, and displays only parsed solver conclusions. An unavailable executable or a solver error is shown to the user; no Python recommendation fallback is presented as an IDP result.

## Data validation

Book IDs are expected to remain disjoint. The generator rejects duplicate IDs and a catalog count other than 31. Age groups follow the unified vocabulary (`Under12`, `To15`, `To17`, `Adult18Plus`). The source individual IDP outputs and rule files are preserved.
