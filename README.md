# BookWise — Book Recommendation Expert System

A small knowledge-based book recommender for the ISAR group project. The user's preferences and restrictions are turned into IDP facts, and IDP derives the matches, exclusions and recommendations from the FOL rules. Python only collects input and formats facts; it does not decide recommendations.

| Member | Rules | Area                                          |
|--------|-------|-----------------------------------------------|
| Angel  | 1–12  | Genres, interests, authors                    |
| Kabir  | 13–24 | Language, reading level, length, age, format  |
| Arjun  | 25–36 | Exclusions, thresholds, recommendations       |

## Project structure

| Folder      | Contents                                              |
|-------------|-------------------------------------------------------|
| `database/` | Book records (JSON) and the data dictionary           |
| `fol/`      | FOL translations and modelling notes                  |
| `idp/`      | IDP models (vocabulary, facts, theory) per rule group |
| `app/`      | Streamlit demo                                        |
| `tests/`    | Scenario inputs, expected and actual results          |
| `output/`   | Saved IDP system output                               |
| `report/`   | LaTeX report and Markdown subsection drafts           |

The team work plan and a summary of the course requirements are in `BookWise_ISAR_Project_Guide_Team_Division.docx`.

## Run the demo

```sh
python -m pip install -r requirements.txt
python -m streamlit run app/bookwise_app.py   # combined app
python -m streamlit run app/preferences.py    # rules 1–12 form only
python -m streamlit run app/suitability.py    # rules 13–24 form only
```

The combined app has three tabs: book preferences and suitability, full book catalogue and the saved IDP outputs from the tests.

## Run the logical model

```text
idp idp/rules_angel.txt
idp idp/rules_kabir.txt
```

## Report

The first draft of the report can be found in `report/`.

## Shared-model integration

Predicate names are consistent across IDP, the FOL notes and the app, including `ReadingLevelOf` (distinct from the `ReadingLevel` type). JSON labels become IDP names with spaces, punctuation and accents removed (`idp_id` in `app/preferences.py`), so "Science Fiction" becomes `ScienceFiction`. Age classes are `AllAges`, `Age12Plus`, `Age16Plus` and `Age18Plus`; the user age groups allowed for each are listed in `AgeClassAllows`.
