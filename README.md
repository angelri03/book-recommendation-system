# BookWise — Knowledge-Based Book Recommendation System

**Group 2:** Arjun Adhikari, Kabirahmed Hawawala, Angelica Rings

BookWise is an Intelligent Systems project that implements a knowledge-based book recommendation system using First-Order Logic (FOL) and IDP3.

The system evaluates user preferences, reading suitability, content restrictions, and mandatory criteria to produce recommendations. It also provides explanations for why a book is recommended or excluded.

**Live browser demo:** https://angelri03.github.io/book-recommendation-system/demo.html

## 1. Project Overview

BookWise uses 36 logical rules divided into three parts:

| Contributor | Rules | Main responsibility |
|---|---:|---|
| Angelica | 1–12 | Genre, interest, author matching and primary genre preferences |
| Kabir | 13–24 | Language, reading level, book length, age suitability, content restrictions and format |
| Arjun | 25–36 | User exclusions, mandatory criteria, matching thresholds, recommendations and explanations |

The project contains a catalogue of 37 books and combines the three rule sections into one unified IDP3 model.

## 2. Project Structure

```text
BookWise/
├── app/
│   ├── bookwise_app.py
│   ├── idp_runner.py
│   ├── preferences.py
│   ├── results.py
│   └── suitability.py
│
├── database/
│   ├── books_angel.json
│   ├── books_kabir.json
│   ├── books_arjun.json
│   └── data_dictionary.md
│
├── docs/
│   └── integration_notes.md
│
├── fol/
│   ├── rules_01_12.md
│   ├── rules_13_24.md
│   └── rules_25_36.md
│
├── idp/
│   ├── bookwise_complete.txt
│   ├── rules_angel.txt
│   ├── rules_kabir.txt
│   └── rules_arjun.txt
│
├── output/
│   ├── idp_output_angel.txt
│   ├── idp_output_kabir.txt
│   ├── idp_output_arjun.txt
│   └── idp_output_complete.txt
│
├── report/
│   └── group_2_report.pdf
│
├── scripts/
│   └── build_unified_idp.py
│
├── tests/
│   ├── angel_scenarios.md
│   ├── kabir_scenarios.md
│   ├── arjun_scenarios.md
│   ├── integration_scenarios.md
│   └── check_demo.js
│
├── demo.html
└── README.md
```

## 3. Browser Demonstration

The project includes an interactive HTML/JavaScript demonstration.

**Online:** https://angelri03.github.io/book-recommendation-system/demo.html

To run it locally:

1. Download or clone the repository.
2. Open the project folder.
3. Open `demo.html` in a modern web browser.
4. Select preferences and restrictions.
5. Click the recommendation button to view the results.

The browser demonstration supports:
- Genre, interest and author preferences.
- Language, reading level, length and format preferences.
- Age suitability checks.
- Rejected content and other exclusions.
- Mandatory criteria.
- Recommendation matching and thresholds.
- Explanations for recommendations.
- Resetting the user profile and handling empty results.

**Important:** The HTML demonstration reproduces the recommendation logic in JavaScript. It does not execute the IDP3 solver. The formal IDP3 model is provided separately.

## 4. Running the IDP3 Model

The unified model containing all 36 rules is:

```text
idp/bookwise_complete.txt
```

To execute it:

1. Install or open an environment that supports IDP3.
2. Open `idp/bookwise_complete.txt` in the IDP3 editor.
3. Execute the model.
4. Inspect the generated model and derived relations in the output.

The unified model includes the vocabulary, structure, theory and execution procedure.

The individual files are also provided:

- `idp/rules_angel.txt`
- `idp/rules_kabir.txt`
- `idp/rules_arjun.txt`

These preserve the individual contributions and can be executed independently.

If an IDP3 command-line executable is available, the unified model can also be run from the repository root using:

```bash
idp idp/bookwise_complete.txt
```

## 5. First-Order Logic Documentation

The formal rule descriptions are available in the `fol/` directory:

| File | Rules |
|---|---|
| `fol/rules_01_12.md` | Genre, interest and author preferences |
| `fol/rules_13_24.md` | Reading suitability and content restrictions |
| `fol/rules_25_36.md` | Exclusions, eligibility and recommendations |

These documents describe the logical rules implemented in the IDP3 models.

## 6. Book Database

The book catalogue is stored in three JSON files:

- `database/books_angel.json`
- `database/books_kabir.json`
- `database/books_arjun.json`

Together, they contain 37 unique book records.

The datasets provide information such as:
- Book title and author.
- Genres and interests.
- Available languages and formats.
- Reading level and length.
- Age classification.
- Content tags.

The unified model uses the combined catalogue.

## 7. Updating the Book Catalogue

The project includes a Python script that regenerates the book facts in the unified IDP model and the embedded browser demo catalogue from the JSON datasets.

After modifying the book database, run this command from the repository root:

```bash
python scripts/build_unified_idp.py
```

The script checks for duplicate book IDs and validates the expected catalogue size before generating the updated data.

After regeneration, execute the unified IDP model again and check the browser demonstration.

## 8. Test Scenarios and Execution Outputs

The `tests/` directory contains scenarios covering the individual rule contributions and the integrated recommendation system.

The scenarios include:
- Multiple genre and interest preferences.
- Empty genre preferences.
- Language and reading-level matching.
- Age restrictions.
- Rejected content.
- Previously read and disliked books.
- Mandatory criteria.
- High-match and alternative recommendations.
- No-recommendation outcomes.

The `output/` directory preserves the available IDP execution outputs for the individual models and the unified model.

The output files should be interpreted according to their respective model and test configuration.

## 9. Additional Documentation

Further implementation and integration details are available in:

- `docs/integration_notes.md` — integration decisions, model relationships and execution details.
- `database/data_dictionary.md` — book dataset fields and their meanings.
- `tests/integration_scenarios.md` — expected outcomes for integrated scenarios.

## 10. Project Deliverables

The repository includes:

1. Formal First-Order Logic rule documentation.
2. Individual IDP3 models for the three contributors.
3. A unified IDP3 model containing all 36 rules.
4. Book datasets containing 37 unique records.
5. An interactive HTML/JavaScript browser demonstration.
6. Test scenarios and execution output files.
7. Project report and supporting documentation.

---

**BookWise — An Explainable Knowledge-Based Book Recommendation System**

Intelligent Systems: Agents and Reasoning  
Master in Information and Computer Sciences  
University of Luxembourg