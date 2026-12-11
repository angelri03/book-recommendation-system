# BookWise ISAR project workspace

This workspace currently contains Kabir's Person 2 contribution. It does not contain shared Angel Rules 1–12, Arjun Rules 25–36, or a full Streamlit application entry point. The suitability model is complete and self-contained for the files currently present; merge its vocabulary and facts into the team's agreed shared model when those files are available.

## Project files

- `idp/rules_kabir.txt` — IDP text file in the same format as `idp_example_familytree.txt`, with vocabulary, ten-book structure, Rules 13–24, and `main` procedure.
- `database/books_kabir.json` — the ten source book records B021–B030.
- `app/suitability.py` — Streamlit inputs and IDP fact formatting only; it does not compute recommendations.
- `fol/rules_13_24.md` — readable FOL statements and modelling notes.
- `tests/person2_scenarios.md` — required scenario inputs, expected conclusions, and IDP run status.
- `report/suitability_subsection_draft.md` — report prose.

## Run

With Streamlit installed:

```powershell
python -m pip install streamlit
python -m streamlit run app/suitability.py
```

Run the logical model with the course IDP executable from the project root:

```text
idp idp/rules_kabir.txt
```

The exact executable command may differ by the course installation. The current workspace has neither Streamlit nor an IDP executable installed, so those commands have not been run here. The Streamlit form downloads the preference facts; replace the profile assignments in structure `S` before running IDP.

## Shared-model integration

The model uses one vocabulary and one structure in the available project. Predicate names are consistent across IDP, the FOL notes, and the UI payload, including `ReadingLevelOf` (distinct from the `ReadingLevel` type). Book languages, levels, lengths, age classes, content tags, and formats are encoded from `books_kabir.json`. The age classes are normalized to `AllAges`, `Age12Plus`, `Age16Plus`, and `Age18Plus`, with the allowed user age groups listed in `AgeClassAllows`.

The project guide and teammates' modules were not present in this checkout, so no claims are made about compatibility with their declarations. Preserve the existing shared vocabulary when merging and resolve any naming differences once those files are supplied.
