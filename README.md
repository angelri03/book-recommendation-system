# BookWise — Book Recommendation Expert System

## Project structure

| Folder      | Contents                                     |
|-------------|----------------------------------------------|
| `database/` | Book records (JSON) and field definitions    |
| `fol/`      | FOL translations and modelling notes         |
| `idp/`      | IDP models: vocabulary                       |
| `app/`      | Streamlit input forms                        |
| `tests/`    | Scenario inputs, expected and actual results |
| `output/`   | Saved IDP output                             |
| `report/`   | Report subsection drafts                     |

## Run

With Streamlit installed:

```powershell
python -m pip install streamlit
python -m streamlit run app/bookwise_app.py   # combined app
python -m streamlit run app/suitability.py
python -m streamlit run app/preferences.py
```

Run the logical model with the course IDP executable from the project root:

```text
idp idp/rules_angel.txt
idp idp/rules_kabir.txt
```

The exact executable command may differ by the course installation. The current workspace has neither Streamlit nor an IDP executable installed, so those commands have not been run here. The Streamlit form downloads the preference facts; replace the profile assignments in structure `S` before running IDP.

## Shared-model integration

The model uses one vocabulary and one structure in the available project. Predicate names are consistent across IDP, the FOL notes, and the UI payload, including `ReadingLevelOf` (distinct from the `ReadingLevel` type). Book languages, levels, lengths, age classes, content tags, and formats are encoded from `books_kabir.json`. The age classes are normalized to `AllAges`, `Age12Plus`, `Age16Plus`, and `Age18Plus`, with the allowed user age groups listed in `AgeClassAllows`.

The project guide and teammates' modules were not present in this checkout, so no claims are made about compatibility with their declarations. Preserve the existing shared vocabulary when merging and resolve any naming differences once those files are supplied.
