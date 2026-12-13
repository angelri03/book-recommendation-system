## Exclusions, recommendation decisions and explanations (Member 3: Rules 25–36)

The decision module combines the preference matches from Rules 1–12 and the suitability predicates from Rules 13–24 to determine book eligibility, apply explicit user exclusions, classify recommendations into priority tiers, and generate grounded explanations. Book records `B011`–`B020` are stored in `database/books_arjun.json` (10 real books across philosophy, science, psychology, politics, fantasy, adventure, personal growth, mystery, literature, and ethics) and encoded in `idp/rules_arjun.txt`, completing a 31-book shared catalogue (`B001`–`B031`) with zero duplicate IDs.

### Hard exclusions and mandatory validation (Rules 25–29)

To ensure that unacceptable books can never be recommended regardless of soft-match strength, Rules 25–28 define four explicit exclusion predicates: `ExcludedByRead` (previously read books treated as a hard exclusion), `ExcludedByDislikedBook`, `ExcludedByGenre`, and `ExcludedByAuthor`. These are combined with Kabir's suitability exclusions (`ContentExcluded` and `¬AgeSuitable`) into a single `Excluded(u,b)` relation.

Rule 29 introduces `MandatoryCriterion(u,c)` over the seven preference categories (`GenreCrit`, `InterestCrit`, `AuthorCrit`, `LanguageCrit`, `LevelCrit`, `LengthCrit`, `FormatCrit`). Each upstream match predicate is mapped into `CriterionMatched(u,b,c)`, and `MandatorySatisfied(u,b)` requires every criterion marked mandatory by the user to be matched. If the user selects no mandatory criteria, `MandatorySatisfied` holds vacuously so blank settings never falsely disqualify a book. A book is `Eligible(u,b)` if and only if it is not excluded and satisfies all mandatory criteria.

### Combined matching, thresholds, explanations and empty outcomes (Rules 30–36)

Rather than recommending a book on a single attribute match, Rule 31 defines `MatchCount(u,b)` as the count of distinct matched criteria across all seven categories (`#{c : CriterionMatched(u,b,c)}`). Rule 30 sets the minimum qualifying threshold at `MatchCount ≥ 2` (`MeetsMinThreshold`), while Rule 33 defines `HighMatchRecommendation` for eligible books meeting `MatchCount ≥ 4` or `MatchCount ≥ 3 ∧ PrimaryGenreMatch(u,b)` (integrating Rule 3's primary-genre priority).

Rule 34 provides a graceful fallback: `AlternativeRecommendation(u,b)` selects eligible books meeting the minimum threshold *only* when no book reaches `HighMatchRecommendation` for that user. Rule 32 unifies both tiers into `Recommended(u,b)`. For transparency, Rule 35 derives `RecommendationReason(u,b,c)` directly inside IDP from `Recommended(u,b) ∧ CriterionMatched(u,b,c)`, grounding every explanation in the exact logical facts that produced it. Finally, Rule 36 derives `NoRecommendation(u)` when no book satisfies eligibility and the minimum threshold.

### Refinements and additions relative to the 10 initial project rules

Relative to Section 13 of the course project specification, this module documents both targeted refinements and new rules:
- **Refined:** Starting Rule 3 (already read) was formalized as a strict hard exclusion (`ExcludedByRead`); Starting Rule 4 (at least one match) was strengthened to combined multi-attribute matching (`MatchCount ≥ 2`); Starting Rule 8 (timestamp + generating rule) was adapted into IDP-derived `RecommendationReason(u,b,c)` (omitting runtime timestamps from static FOL); Starting Rule 9 (disliked book/author) was split into separate traceable predicates (`ExcludedByDislikedBook`, `ExcludedByAuthor`); Starting Rule 10 (highly rated + multiple matches) was operationalized without external star ratings via the two-tier threshold (`HighMatchRecommendation` vs. `AlternativeRecommendation`).
- **Added:** Rule 27 (`ExcludedByGenre`), Rule 29 (`MandatoryCriterion` / `MandatorySatisfied`), Rule 34 (`AlternativeRecommendation` fallback), and Rule 36 (`NoRecommendation` explicit empty-result state).

### Demo integration

`app/results.py` (also integrated into `app/bookwise_app.py`) collects exclusion and mandatory-criterion inputs to generate runnable IDP3 fact blocks, and parses actual IDP3 `printmodels` output to display High-Match recommendations, Alternative recommendations, grounded `RecommendationReason` badges, Excluded books with exact exclusion causes, and the No-Recommendation notice. Python performs no recommendation logic; all conclusions come directly from IDP3.

---

### LLM / Agent Strategy & Verification Notes (for Page 3 of the Report)

1. **Decomposition:** The 36 rules were split into three 12-rule modules sharing one vocabulary and JSON schema; Arjun's module was drafted after inspecting Angel's (`rules_angel.txt`) and Kabir's (`rules_kabir.txt`) exact predicate names and IDP3 conventions.
2. **Dataset iteration & verification:** An initial draft of `books_arjun.json` used generic category titles (e.g., *"Philosophy"*), empty `authors`/`languages`/`formats` lists, non-standard genre labels (`"Non-Fiction"` instead of `"Nonfiction"`), and `book_id` `B031` (which collided with Angel's *Of Mice and Men*). Reviewing the workspace files caught all four issues; the 10 themes were mapped to real books (`B011`–`B020`) and verified with an automated Python schema check across all 31 books (`B001`–`B031`), confirming unique IDs, non-empty required fields, and strict adherence to allowed categorical values.
3. **FOL & IDP3 verification:** During formalization, naming `Criterion` constants `Genre`, `Author`, `Language`, and `Format` risked clashing with the existing IDP3 type names; constants were therefore suffixed (`GenreCrit`, `AuthorCrit`, etc.). Three test scenarios (`UserE`, `UserF`, `UserG` in `tests/arjun_scenarios.md`) were manually traced against the theory to verify exclusions, mandatory filtering, high-vs-alternative tiering, explanations, and `NoRecommendation`, before running `idp/rules_arjun.txt` in the KU Leuven IDP3 Online IDE to record actual solver output in `output/idp_output_arjun.txt`.
