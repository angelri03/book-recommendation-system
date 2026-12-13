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
python -m streamlit run app/bookwise_app.py   # combined app (all 36 rules)
python -m streamlit run app/preferences.py    # rules 1–12 form only
python -m streamlit run app/suitability.py    # rules 13–24 form only
python -m streamlit run app/results.py        # rules 25–36 exclusions & IDP results viewer
```

The combined app has four tabs: book preferences/suitability/exclusions, recommendation results & explanations (parsed directly from IDP3 output), full book catalogue (31 books, `B001`–`B031`), and saved IDP outputs from the tests.

## Run the logical model

You can run any IDP3 model in the KU Leuven Online IDE (`https://idp.cs.kuleuven.be/idp/`) or with a local `idp` installation:

```sh
idp idp/rules_angel.txt
idp idp/rules_kabir.txt
idp idp/rules_arjun.txt
```

### Optional: Run locally with Docker

KU Leuven's official IDP3 documentation recommends the `krrkul/idp3` Docker image for macOS and Windows users who do not have a native `idp` binary installed:

```sh
docker run --rm --platform linux/amd64 -v "$(pwd)/idp:/work" krrkul/idp3 idp /work/rules_angel.txt
docker run --rm --platform linux/amd64 -v "$(pwd)/idp:/work" krrkul/idp3 idp /work/rules_kabir.txt
docker run --rm --platform linux/amd64 -v "$(pwd)/idp:/work" krrkul/idp3 idp /work/rules_arjun.txt
```

Saved solver outputs for each module are stored in `output/`:
- `output/idp_output_angel.txt` (Rules 1–12)
- `output/idp_output_kabir.txt` (Rules 13–24)
- `output/idp_output_arjun.txt` (Rules 25–36)

## Report

The report drafts and final PDF can be found in `report/`.

## Shared-model integration

Predicate names are consistent across IDP, the FOL notes and the app, including `ReadingLevelOf` (distinct from the `ReadingLevel` type) and `Criterion` constants (`GenreCrit`, `InterestCrit`, `AuthorCrit`, `LanguageCrit`, `LevelCrit`, `LengthCrit`, `FormatCrit`) in Rules 25–36. JSON labels become IDP names with spaces, punctuation and accents removed (`idp_id` in `app/preferences.py`), so "Science Fiction" becomes `ScienceFiction`. Age classes are `AllAges`, `Age12Plus`, `Age16Plus` and `Age18Plus`; the user age groups allowed for each are listed in `AgeClassAllows`.

Book IDs are disjoint across members: Angel (`B001`–`B010`, `B031`), Arjun (`B011`–`B020`), and Kabir (`B021`–`B030`), totaling 31 unique books.
