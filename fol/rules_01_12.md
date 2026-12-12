# BookWise preference rules 1–12

## Shared vocabulary

Types: `User`, `Book`, `Genre`, `Interest`, `Author`, and `Count` (integers 0–10). `Technology` and `Education` are constants of type `Interest`.

Input relations: `LikesGenre(u,g)`, `PrimaryGenre(u,g)`, `LikesInterest(u,i)`, `PrefersAuthor(u,a)`.
Book facts: `HasGenre(b,g)`, `HasInterest(b,i)`, `WrittenBy(b,a)`, `RelatedTopic(t,i)`.

All derived predicates are defined with ↔, so they are true exactly when their condition holds. In IDP they are written with `<=>`. Kabir's module writes the same thing as two implications.

## Data integrity

`∀b ∃g HasGenre(b,g)` and `∀b ∃a WrittenBy(b,a)`. Every book has at least one genre and one author.

## Rules

1. **Genre match**

    `∀u,b: GenreMatch(u,b) ↔ ∃g (LikesGenre(u,g) ∧ HasGenre(b,g))`

2. **Multiple genre match.** Each matching genre is recognised.

    `∀u,b,g: MatchedGenre(u,b,g) ↔ LikesGenre(u,g) ∧ HasGenre(b,g)`

    `∀u,b: GenreMatchCount(u,b) = #{g | MatchedGenre(u,b,g)}`

3. **Primary genre preference**

    `∀u,g: PrimaryGenre(u,g) → LikesGenre(u,g)`

    `∀u,g,h: PrimaryGenre(u,g) ∧ PrimaryGenre(u,h) → g = h`

    `∀u,b: PrimaryGenreMatch(u,b) ↔ ∃g (PrimaryGenre(u,g) ∧ HasGenre(b,g))`

    `∀u,b: SecondaryGenreMatch(u,b) ↔ GenreMatch(u,b) ∧ ¬PrimaryGenreMatch(u,b)`

4. **Multi-genre book.** One book satisfies several genre preferences at once.

    `∀u,b: MultiGenreMatch(u,b) ↔ ∃g₁,g₂ (g₁ ≠ g₂ ∧ MatchedGenre(u,b,g₁) ∧ MatchedGenre(u,b,g₂))`

5. **Interest match.** Direct tag, or a tag related to the interest.

    `∀u,b,i: MatchedInterest(u,b,i) ↔ LikesInterest(u,i) ∧ (HasInterest(b,i) ∨ ∃t (HasInterest(b,t) ∧ RelatedTopic(t,i)))`

    `∀u,b: InterestMatch(u,b) ↔ ∃i MatchedInterest(u,b,i)`

6. **Multiple interest matches**

    `∀u,b: InterestMatchCount(u,b) = #{i | MatchedInterest(u,b,i)}`

    `∀u,b: MultiInterestMatch(u,b) ↔ ∃i₁,i₂ (i₁ ≠ i₂ ∧ MatchedInterest(u,b,i₁) ∧ MatchedInterest(u,b,i₂))`

7. **Technology interest**

    `∀u,b: LikesInterest(u,Technology) ∧ ∃t (HasInterest(b,t) ∧ RelatedTopic(t,Technology)) → MatchedInterest(u,b,Technology)`

8. **Educational interest**

    `∀u,b: LikesInterest(u,Education) ∧ ∃t (HasInterest(b,t) ∧ RelatedTopic(t,Education)) → MatchedInterest(u,b,Education)`

9. **Preferred author**

    `∀u,b: AuthorMatch(u,b) ↔ ∃a (PrefersAuthor(u,a) ∧ WrittenBy(b,a))`

10. **Multiple preferred authors**

    `∀u,b,a: MatchedAuthor(u,b,a) ↔ PrefersAuthor(u,a) ∧ WrittenBy(b,a)`

    `∀u,b: MultiAuthorMatch(u,b) ↔ ∃a₁,a₂ (a₁ ≠ a₂ ∧ MatchedAuthor(u,b,a₁) ∧ MatchedAuthor(u,b,a₂))`

11. **Author and genre combination**

    `∀u,b: AuthorGenreMatch(u,b) ↔ AuthorMatch(u,b) ∧ GenreMatch(u,b)`

12. **No genre preference**

    `∀u: NoGenrePreference(u) ↔ ¬∃g LikesGenre(u,g)`

    `∀u,b: GenreSatisfied(u,b) ↔ GenreMatch(u,b) ∨ NoGenrePreference(u)`
