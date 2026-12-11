# BookWise suitability rules 13–24

## Shared vocabulary

The model uses `User`, `Book`, `Language`, `ReadingLevel`, `LengthCategory`, `Format`, `AgeGroup`, `AgeClass`, and `ContentTag` as finite types. `ReadingLevelOf` is the user-to-level relation; this name keeps it distinct from the `ReadingLevel` type.

## Rules

13–14. **Language and multiple language preferences**

`∀u,b: LanguageMatch(u,b) ↔ ∃l (PrefersLanguage(u,l) ∧ AvailableIn(b,l))`

A book matches when at least one preferred language is available.

15–17. **Reading level, beginner and advanced suitability**

`∀u,b: LevelMatch(u,b) ↔ ∃r (ReadingLevelOf(u,r) ∧ BookLevel(b,r))`

Beginner and advanced matches are the `r = Beginner` and `r = Advanced` instances of this general rule. Other levels use the same equality rule.

18–20. **Preferred length, short and long books**

`∀u,b: LengthMatch(u,b) ↔ ∃k (PrefersLength(u,k) ∧ BookLength(b,k))`

The short and long rules are the corresponding category instances. Medium books are handled by the general rule in the same way.

21. **Age suitability**

`∀u,b: AgeSuitable(u,b) ↔ ∃g,c (UserAgeGroup(u,g) ∧ BookAgeClass(b,c) ∧ AgeClassAllows(c,g))`

22. **Age classification**

Each book has exactly one `BookAgeClass` fact in the dataset. The IDP theory requires at least one and prevents two distinct classes for the same book.

23. **Content restrictions and hard exclusion**

`∀u,b: Excluded(u,b) ↔ (∃t (RejectsContent(u,t) ∧ HasContentTag(b,t))) ∨ (∃g,c (UserAgeGroup(u,g) ∧ BookAgeClass(b,c) ∧ ¬AgeClassAllows(c,g)))`

Rejected content and age incompatibility are hard exclusions. A match on language, reading level, length, or format cannot cancel `Excluded`.

24. **Preferred format**

`∀u,b: FormatMatch(u,b) ↔ ∃f (PrefersFormat(u,f) ∧ AvailableInFormat(b,f))`

## Preference semantics

Language, level, length, and format predicates are soft match evidence. They are defined from the relevant preference facts; when an optional preference is absent, its match predicate is false. The IDP theory does not interpret absence as a hard failure or exclusion. `AgeSuitable` and `Excluded` are hard-eligibility facts for the recommendation rules to consume.
