# BookWise — Book Recommendation Expert System

BookWise is an ISAR academic project that combines preference matching, reading suitability, hard exclusions, and explainable recommendations in one IDP3 model.

**Live demo:** [angelri03.github.io/book-recommendation-system/demo.html](https://angelri03.github.io/book-recommendation-system/demo.html)

| Contributor | Rules | Focus |
|---|---:|---|
| Angel | 1–12 | Genres, interests, authors, primary genre, blank genre preference |
| Kabir | 13–24 | Language, reading level, length, age suitability, content restrictions, format |
| Arjun | 25–36 | User exclusions, mandatory criteria, thresholds, recommendation tiers, explanations |

## Project structure

| Path | Contents |
|---|---|
| `idp/bookwise_complete.txt` | Canonical unified IDP3 model for all 36 rules and 31 books |
| `idp/rules_angel.txt`, `rules_kabir.txt`, `rules_arjun.txt` | Preserved member models |
| `database/books_*.json` | Three source datasets (31 unique book IDs) |
| `fol/` | FOL rule documents |
| `app/` | Streamlit workflow and IDP3 runner |
| `demo.html` | Interactive browser demonstration, not a live solver |
| `tests/` | Source scenarios and unified integration scenarios |
| `output/` | Original module outputs and unified execution status file |
| `docs/integration_notes.md` | Integration decisions and execution instructions |

## Run the Streamlit app

```sh
python -m pip install -r requirements.txt
python -m streamlit run app/bookwise_app.py
```

The app loads all three JSON datasets, gathers preferences and restrictions, and sends a profile-specific copy of the unified model to the `idp` command-line executable. It displays recommendations only when IDP returns model output. If IDP is not installed or returns an error, the app explains the issue and offers the input model for inspection.

## Run the unified IDP model

Install/activate IDP 3, then from the repository root run:

```sh
idp idp/bookwise_complete.txt
```

The app uses the same executable with profile facts substituted into a temporary copy. This workspace has no `idp` or Docker executable, so the unified model has not been executed here. `output/idp_output_complete.txt` records the execution status and exact command; it does not contain fabricated solver results. See [integration notes](docs/integration_notes.md) for rule mapping details.

## Open the browser demo

Try it online, or open `demo.html` locally. It embeds all 31 JSON book records and reproduces the rule flow in browser JavaScript. It is an interactive demonstration and does not run IDP. Preferences, exclusions, age checks, matching thresholds, reset, and no-result behavior work locally in the page.

After changing a dataset, regenerate both the unified model facts and embedded demo catalog:

```sh
python scripts/build_unified_idp.py
```

## Existing module-level results

`output/idp_output_angel.txt`, `output/idp_output_kabir.txt`, and `output/idp_output_arjun.txt` are the saved original per-member outputs. They are retained as references and are not unified solver output.
