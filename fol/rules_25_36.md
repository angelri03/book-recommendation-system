# BookWise exclusion, recommendation and explanation rules 25–36

## Shared vocabulary

This module builds on the shared types `User`, `Book`, `Genre`, `Author`, and adds:

- `Criterion` — finite type of the seven preference categories: `{Genre, Interest, Author, Language, Level, Length, Format}`.
- `Count` — integer subrange `{0..7}` representing how many distinct preference criteria a book satisfies for a user.

It consumes the upstream match and suitability predicates produced by Rules 1–24:
- Preference matches (Angel): `GenreMatch(u,b)`, `PrimaryGenreMatch(u,b)`, `InterestMatch(u,b)`, `AuthorMatch(u,b)`, `HasGenre(b,g)`, `WrittenBy(b,a)`.
- Suitability & hard checks (Kabir): `LanguageMatch(u,b)`, `LevelMatch(u,b)`, `LengthMatch(u,b)`, `FormatMatch(u,b)`, `AgeSuitable(u,b)`, `ContentExcluded(u,b)`.

User exclusion and mandatory-preference inputs:
- `HasRead(u,b)` — user `u` has already read book `b`.
- `DislikesBook(u,b)` — user `u` explicitly dislikes book `b`.
- `DislikesGenre(u,g)` — user `u` explicitly rejects genre `g`.
- `ExcludesAuthor(u,a)` — user `u` explicitly excludes author `a`.
- `MandatoryCriterion(u,c)` — user `u` designates criterion `c` as mandatory.

---

## Rules

### 25. Previously read (hard exclusion)

`∀u,b: ExcludedByRead(u,b) ↔ HasRead(u,b)`

A book the user has already read is excluded from new recommendations.

### 26. Disliked book

`∀u,b: ExcludedByDislikedBook(u,b) ↔ DislikesBook(u,b)`

A book explicitly disliked by the user is excluded.

### 27. Disliked genre

`∀u,b: ExcludedByGenre(u,b) ↔ ∃g (DislikesGenre(u,g) ∧ HasGenre(b,g))`

A book belonging to any genre explicitly rejected by the user is excluded.

### 28. Excluded author

`∀u,b: ExcludedByAuthor(u,b) ↔ ∃a (ExcludesAuthor(u,a) ∧ WrittenBy(b,a))`

A book written by any author explicitly excluded by the user is excluded.

### Combined hard exclusion

`∀u,b: Excluded(u,b) ↔ ExcludedByRead(u,b) ∨ ExcludedByDislikedBook(u,b) ∨ ExcludedByGenre(u,b) ∨ ExcludedByAuthor(u,b) ∨ ContentExcluded(u,b) ∨ ¬AgeSuitable(u,b)`

Any hard exclusion (Rules 21, 23, 25–28) disqualifies a book regardless of how many soft preferences it matches.

### 29. Mandatory preference validation

First, map each upstream match predicate to the uniform relation `CriterionMatched(u,b,c)`:

```text
∀u,b: CriterionMatched(u,b,Genre)    ↔ GenreMatch(u,b)
∀u,b: CriterionMatched(u,b,Interest) ↔ InterestMatch(u,b)
∀u,b: CriterionMatched(u,b,Author)   ↔ AuthorMatch(u,b)
∀u,b: CriterionMatched(u,b,Language) ↔ LanguageMatch(u,b)
∀u,b: CriterionMatched(u,b,Level)    ↔ LevelMatch(u,b)
∀u,b: CriterionMatched(u,b,Length)   ↔ LengthMatch(u,b)
∀u,b: CriterionMatched(u,b,Format)   ↔ FormatMatch(u,b)
```

Then validate mandatory preferences and derive overall eligibility:

`∀u,b: MandatorySatisfied(u,b) ↔ ∀c (MandatoryCriterion(u,c) → CriterionMatched(u,b,c))`

`∀u,b: Eligible(u,b) ↔ ¬Excluded(u,b) ∧ MandatorySatisfied(u,b)`

If `MandatoryCriterion(u,c)` is empty, `MandatorySatisfied(u,b)` is vacuously true so blank mandatory settings never falsely disqualify a book.

### 30. Minimum preference matching & 31. Combined preference matching

Count the distinct matched preference categories across all seven attributes (Rule 31 — combined matching):

`∀u,b: MatchCount(u,b) = #{ c ∈ Criterion : CriterionMatched(u,b,c) }`

Apply the agreed minimum matching threshold (Rule 30 — at least 2 distinct matched criteria):

`∀u,b: MeetsMinThreshold(u,b) ↔ MatchCount(u,b) ≥ 2`

### 32. Final recommendation condition

`∀u,b: Recommended(u,b) ↔ HighMatchRecommendation(u,b) ∨ AlternativeRecommendation(u,b)`

Because both `HighMatchRecommendation` and `AlternativeRecommendation` require `Eligible(u,b)` and at least `MeetsMinThreshold(u,b)`, a book is recommended only when it is not excluded, satisfies all mandatory preferences, and meets the agreed matching threshold.

### 33. High-match recommendation

`∀u,b: MeetsHighThreshold(u,b) ↔ MatchCount(u,b) ≥ 4 ∨ (MatchCount(u,b) ≥ 3 ∧ PrimaryGenreMatch(u,b))`

`∀u,b: HighMatchRecommendation(u,b) ↔ Eligible(u,b) ∧ MeetsHighThreshold(u,b)`

A book is labelled a high-match recommendation if it is eligible and matches at least 4 distinct preference categories (or 3 categories including the user's primary genre, respecting Rule 3).

### 34. Alternative recommendation

`∀u,b: AlternativeRecommendation(u,b) ↔ Eligible(u,b) ∧ MeetsMinThreshold(u,b) ∧ ¬MeetsHighThreshold(u,b) ∧ ¬∃b2 HighMatchRecommendation(u,b2)`

If no book reaches the high-match threshold for user `u`, eligible books that satisfy the minimum threshold (`MatchCount ≥ 2`) are returned as alternative recommendations.

### 35. Recommendation explanation

`∀u,b,c: RecommendationReason(u,b,c) ↔ Recommended(u,b) ∧ CriterionMatched(u,b,c)`

For each recommended book, IDP directly derives the exact set of matched criteria `c` that justified the recommendation.

### 36. No recommendation outcome

`∀u: NoRecommendation(u) ↔ ¬∃b Recommended(u,b)`

When no book satisfies eligibility and the minimum matching threshold, `NoRecommendation(u)` holds so the system explicitly reports that no suitable recommendation was found.

---

## Design decisions documented for the report

- **Previously read books (Rule 25):** Treated as a **hard exclusion** so the system always recommends unread books.
- **Thresholds (Rules 30 & 33):** Minimum threshold is `MatchCount ≥ 2`; high-match threshold is `MatchCount ≥ 4` (or `≥ 3` with `PrimaryGenreMatch`).
- **Missing optional preferences:** If a user leaves an optional preference blank and does not mark it mandatory, it neither excludes a book nor triggers a mandatory failure.
