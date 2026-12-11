# Person 2 IDP scenarios

These are repeatable scenario specifications for `idp/rules_kabir.txt`, formatted like the course's `idp_example_familytree.txt`. The IDP executable is not installed in the current environment, so actual solver output could not be captured. Expected conclusions below are derived from the theory and structure and must be confirmed by running the model where IDP is available.

For each run, keep the dataset and theory unchanged, then replace the listed user profile facts in structure `S`. `UserAgeGroup` is required; the optional preference relations may be empty.

## Scenario A — hard content restriction

Input facts:

```text
PrefersLanguage={(User1,English)}
ReadingLevelOf={(User1,Beginner)}
PrefersLength={(User1,Short)}
PrefersFormat={(User1,Ebook)}
UserAgeGroup={(User1,Adult18Plus)}
RejectsContent={(User1,Violence)}
```

Expected conclusions:

| Book | Soft matches | Hard result |
|---|---|---|
| B021 The Little Prince | `LanguageMatch`, `LevelMatch`, `LengthMatch`, `FormatMatch` | `AgeSuitable`; not `Excluded` |
| B022 Animal Farm | `LanguageMatch`, `LengthMatch`, `FormatMatch`; no `LevelMatch` | `AgeSuitable` and `Excluded` because it has `Violence` |

The final recommendation rules must not return B022 while `Excluded(User1,B022)` holds.

**Actual IDP output:** Not run — no `idp`/`IDP` executable is installed in this environment.

## Scenario B — multiple accepted values and matching predicates

Input facts:

```text
PrefersLanguage={(User1,English);(User1,French)}
ReadingLevelOf={(User1,Intermediate)}
PrefersLength={(User1,Short)}
PrefersFormat={(User1,Ebook)}
UserAgeGroup={(User1,Adult18Plus)}
```

Expected conclusions for B030 The Old Man and the Sea:

```text
LanguageMatch(User1,B030)
LevelMatch(User1,B030)
LengthMatch(User1,B030)
AgeSuitable(User1,B030)
FormatMatch(User1,B030)
~Excluded(User1,B030)
```

**Actual IDP output:** Not run — no `idp`/`IDP` executable is installed in this environment.

## Local checks completed

- JSON structure, unique IDs, required attributes, and allowed categorical values are checked during verification.
- Scenario conclusions were checked against the listed book facts and rule definitions, but are not represented as solver output.
