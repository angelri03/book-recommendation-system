# Arjun (Member 3) IDP scenarios — Rules 25–36

These repeatable scenarios test `idp/rules_arjun.txt` against Arjun's 10 book records (`B011`–`B020` in `database/books_arjun.json`). All three users (`UserE`, `UserF`, `UserG`) are encoded in `structure S` so a single IDP3 run (`idp idp/rules_arjun.txt`) verifies all scenarios at once.

> **Verified with IDP3:** Executed with `krrkul/idp3` (IDP 3.7.1) and saved to `output/idp_output_arjun.txt`. Result: `Number of models: 1`, matching every expected conclusion below.

---

## Scenario E (`UserE`) — Exclusions remove strong matches; one high-match remains

Tests **Rules 25, 26, 27, 28, 29, 30, 31, 32, 33, 35**.

### Input facts (exclusions & mandatory)
```text
HasRead            = {(UserE,B011)}
DislikesBook       = {(UserE,B014)}
DislikesGenre      = {(UserE,Mystery)}
ExcludesAuthor     = {(UserE,FyodorDostoevsky)}
MandatoryCriterion = {(UserE,LanguageCrit)}
```

### Expected conclusions

| Book | MatchCount | Hard exclusion / Eligibility | Outcome |
|---|---:|---|---|
| `B011` *Sophie's World* | 4 (+ PrimaryGenre) | `ExcludedByRead` (Rule 25) → `Excluded` | Not recommended |
| `B014` *Brave New World* | 6 | `ExcludedByDislikedBook` (Rule 26) → `Excluded` | Not recommended |
| `B018` *Murder on the Orient Express* | 6 | `ExcludedByGenre` (`Mystery`, Rule 27) → `Excluded` | Not recommended |
| `B019` *Crime and Punishment* | 6 (+ PrimaryGenre) | `ExcludedByAuthor` (`FyodorDostoevsky`, Rule 28) → `Excluded` | Not recommended |
| `B020` *Meditations* | 5 (+ PrimaryGenre) | `Eligible` (`~Excluded`, satisfies `LanguageCrit`) | **`HighMatchRecommendation`** & **`Recommended`** |

- **Derived explanation (Rule 35):** `RecommendationReason(UserE, B020, c)` holds for `c ∈ {GenreCrit, InterestCrit, LanguageCrit, LevelCrit, FormatCrit}`.
- **`NoRecommendation(UserE)`:** False.

---

## Scenario F (`UserF`) — Mandatory filter & alternative recommendations

Tests **Rules 29, 30, 31, 32, 34, 35**.

### Input facts
```text
MandatoryCriterion = {(UserF,LanguageCrit)}
```
Upstream matches give `B012` and `B017` three matches (`Genre`, `Interest`, `Language`, no primary genre) and `B016` two matches (`Genre`, `Interest`, missing `Language`).

### Expected conclusions

| Book | MatchCount | Eligibility | Outcome |
|---|---:|---|---|
| `B012` *A Brief History of Time* | 3 | `Eligible` (`LanguageCrit` satisfied) | **`AlternativeRecommendation`** & **`Recommended`** |
| `B016` *Into the Wild* | 2 | `~MandatorySatisfied` (fails `LanguageCrit`, Rule 29) → `~Eligible` | Not recommended |
| `B017` *Atomic Habits* | 3 | `Eligible` (`LanguageCrit` satisfied) | **`AlternativeRecommendation`** & **`Recommended`** |

- Because no book reaches `MeetsHighThreshold` (`MatchCount >= 4` or `>= 3` with `PrimaryGenreMatch`), `HighMatchRecommendation` is empty and Rule 34 activates `AlternativeRecommendation` for `B012` and `B017`.
- **Derived explanations (Rule 35):** `RecommendationReason(UserF, B012, c)` and `RecommendationReason(UserF, B017, c)` hold for `c ∈ {GenreCrit, InterestCrit, LanguageCrit}`.
- **`NoRecommendation(UserF)`:** False.

---

## Scenario G (`UserG`) — No suitable recommendation found

Tests **Rules 25, 29, 32, 36**.

### Input facts
```text
HasRead            = {(UserG,B015)}
MandatoryCriterion = {(UserG,GenreCrit); (UserG,LanguageCrit)}
AgeSuitable        = {(UserG,B015); (UserG,B017)}
ContentExcluded    = {(UserG,B018); (UserG,B019)}
```

### Expected conclusions
- `B011`–`B014`, `B016`, `B018`–`B020` are `Excluded` due to `~AgeSuitable` (and `B018`, `B019` also `ContentExcluded`).
- `B015` (*Percy Jackson*) is `ExcludedByRead` (Rule 25).
- `B017` (*Atomic Habits*) has `MatchCount = 0` and fails `MandatoryCriterion` (`GenreCrit`, `LanguageCrit`).
- **`Recommended(UserG, b)`:** Empty for all `b`.
- **`NoRecommendation(UserG)`:** **True** (Rule 36).
