# Person 1 IDP scenarios (rules 1–12)

All four scenarios are already encoded as users `UserA`, `UserB`, `UserC` and `UserD` in structure `S` of `idp/rules_angel.txt`. One run (`idp idp/rules_angel.txt`) produces all of them in a single model. The theory determines every derived predicate, so the run returns exactly one model.

Expected conclusions were derived by hand from the FOL and cross-checked with a small script that applies the same definitions to the JSON data. They were then confirmed with **IDP 3.7.1** (Linux build, run in WSL Ubuntu) on 2026-12-12. The run printed `Number of models: 1`. The full output is saved in `output/idp_output_angel.txt`.

Only books with at least one match are listed; every other book has no match facts for that user.

## Scenario A — book matching multiple genres and interests

Input facts:

```text
LikesGenre    = {(UserA,Romance); (UserA,LiteraryFiction)}
LikesInterest = {(UserA,UnrequitedLove); (UserA,Melancholy); (UserA,Technology)}
```

Expected conclusions:

| Book                                    | GenreMatchCount | InterestMatchCount | Key facts                                                            |
|-----------------------------------------|-----------------|--------------------|----------------------------------------------------------------------|
| **B008 Die Leiden des jungen Werthers** | 2               | 2                  | `MultiGenreMatch`, `MultiInterestMatch` (UnrequitedLove, Melancholy) |
| B005 White Nights                       | 2               | 1                  | `MultiGenreMatch`; UnrequitedLove                                    |
| B004 No Longer Human                    | 1               | 0                  | genre only                                                           |
| B024 Pride and Prejudice                | 1               | 0                  | genre only                                                           |
| B030 The Old Man and the Sea            | 1               | 0                  | genre only                                                           |
| B031 Of Mice and Men                    | 1               | 0                  | genre only                                                           |
| B002 Les Fleurs du mal                  | 0               | 1                  | Melancholy (direct tag)                                              |
| B001 Project Hail Mary                  | 0               | 1                  | Technology via Engineering and SpaceMission (rule 7)                 |
| B003 Nineteen Eighty-Four               | 0               | 1                  | Technology via Surveillance (rule 7)                                 |
| B006 Frankenstein                       | 0               | 1                  | Technology via ArtificialLife (rule 7)                               |
| B026 Dune                               | 0               | 1                  | Technology (direct tag)                                              |
| B027 The Martian                        | 0               | 1                  | Technology (direct tag)                                              |

UserA has no primary genre, so every genre match above is a `SecondaryGenreMatch` and there is no `PrimaryGenreMatch`.

Werther is the only book with both `MultiGenreMatch` and `MultiInterestMatch`. White Nights also matches two genres but only one interest, so Werther has the strongest support (rules 2, 4 and 6).

**Actual IDP output — PASS.** These lines are excerpted from `output/idp_output_angel.txt`:

```text
MultiGenreMatch = { "UserA","B005"; "UserA","B008"; "UserC","B010" }
MultiInterestMatch = { "UserA","B008" }
MatchedInterest includes "UserA","B008","Melancholy"; "UserA","B008","UnrequitedLove"
GenreMatchCount "UserA","B008"->2   InterestMatchCount "UserA","B008"->2
```

All UserA `GenreMatch`, `MatchedInterest` and count values match the table above.

## Scenario B — no genre selected

Input facts:

```text
LikesGenre    = {}            (nothing for UserB)
LikesInterest = {(UserB,Education)}
```

Expected conclusions:

```text
NoGenrePreference(UserB)
GenreSatisfied(UserB,b)   for all 21 books
GenreMatch(UserB,b)       for no book
InterestMatch(UserB,B001)   Biology, rule 8
InterestMatch(UserB,B007)   WritingAdvice, rule 8
InterestMatch(UserB,B010)   Economics, rule 8
InterestMatch(UserB,B027)   Science, rule 8
```

No book is excluded because the genre field is blank (rule 12).

**Actual IDP output — PASS.** `NoGenrePreference = { "UserB" }`. `GenreSatisfied` contains all 21 `UserB` pairs, and `GenreMatch` contains none. `MatchedInterest` contains `"UserB","B001","Education"; "UserB","B007","Education"; "UserB","B010","Education"; "UserB","B027","Education"`.

## Scenario C — primary genre and co-authored book

Input facts:

```text
LikesGenre    = {(UserC,Nonfiction); (UserC,Philosophical); (UserC,ScienceFiction)}
PrimaryGenre  = {(UserC,Nonfiction)}
PrefersAuthor = {(UserC,KarlMarx); (UserC,FriedrichEngels); (UserC,AndyWeir)}
```

Expected conclusions:

| Book                             | Facts                                                                                                                       |
|----------------------------------|-----------------------------------------------------------------------------------------------------------------------------|
| **B010 The Communist Manifesto** | `PrimaryGenreMatch`, `MultiGenreMatch` (Nonfiction, Philosophical), `MultiAuthorMatch` (Marx and Engels) `AuthorGenreMatch` |
| B007 Letters to a Young Poet     | `PrimaryGenreMatch`                                                                                                         |
| B001 Project Hail Mary           | `SecondaryGenreMatch`, `AuthorMatch` (AndyWeir), `AuthorGenreMatch`                                                         |
| B027 The Martian                 | `SecondaryGenreMatch`, `AuthorMatch` (AndyWeir), `AuthorGenreMatch`                                                         |
| B003, B006, B021, B026           | `SecondaryGenreMatch` only                                                                                                  |

B001 and B027 each have only one author, so `MultiAuthorMatch` is false for them (rule 10).

**Actual IDP output — PASS.**

```text
AuthorGenreMatch = { "UserC","B001"; "UserC","B010"; "UserC","B027" }
MultiAuthorMatch = { "UserC","B010" }
PrimaryGenreMatch = { "UserC","B007"; "UserC","B010" }
```

`SecondaryGenreMatch` for UserC is B001, B003, B006, B021, B026 and B027, as expected.

## Scenario D — added broad interests (Mental Health, Self-discovery)

Input facts:

```text
LikesGenre    = {}            (nothing for UserD)
LikesInterest = {(UserD,MentalHealth); (UserD,SelfDiscovery)}
```

No book is tagged `MentalHealth` or `SelfDiscovery` directly. Every match comes through `RelatedTopic` (rule 5).

Expected conclusions:

| Book                                | Matched broad interests                            | Via tag(s)                        |
|-------------------------------------|----------------------------------------------------|-----------------------------------|
| **B004 No Longer Human**            | MentalHealth, SelfDiscovery → `MultiInterestMatch` | Alienation, Depression / Identity |
| **B007 Letters to a Young Poet**    | MentalHealth, SelfDiscovery → `MultiInterestMatch` | Solitude / Creativity             |
| B002 Les Fleurs du mal              | MentalHealth                                       | Melancholy                        |
| B005 White Nights                   | MentalHealth                                       | Loneliness                        |
| B006 Frankenstein                   | MentalHealth                                       | Alienation                        |
| B008 Die Leiden des jungen Werthers | MentalHealth                                       | Melancholy, Depression            |
| B009 Thirteen Reasons Why           | MentalHealth                                       | Depression, Bullying, Loneliness  |
| B031 Of Mice and Men                | MentalHealth                                       | Loneliness                        |
| B029 The Shining                    | MentalHealth                                       | Psychology                        |
| B025 The Alchemist                  | SelfDiscovery                                      | Purpose, PersonalGrowth           |

A book with several Mental Health tags, such as Thirteen Reasons Why, still counts **one** matched interest. `InterestMatchCount` counts the user's interests, not book tags.

**Actual IDP output — PASS.** `MatchedInterest` contains exactly the 12 `UserD` tuples above (10 books; B004 and B007 match both). `MultiInterestMatch` contains `"UserD","B004"; "UserD","B007"`. `NoGenrePreference` contains `"UserD"`.

## Negative check

Add `(UserC,Poetry)` to `PrimaryGenre` and run again. **Actual IDP output — PASS:** `Unsatisfiable`, `Number of models: 0`. It is unsatisfiable for two reasons:

- Poetry is not in `LikesGenre`.
- UserC would have two primary genres.

Both violate rule 3.
