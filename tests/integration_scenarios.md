# BookWise unified integration scenarios

These are expected outcomes from the integrated Rules 1–36 and the 37 JSON records. They are scenario specifications, not claims of IDP execution. User inputs use the app labels; the corresponding IDP vocabulary names are shown in parentheses where useful. A soft preference with no matching book is not itself a hard exclusion. The final recommendation threshold is at least two distinct matched criteria; a high match has four criteria, or three including a primary genre.

## Shared facts and conventions

- Catalog: all 37 unique IDs `B001`–`B037` from `database/books_*.json`.
- Content tags: `Violence`, `StrongLanguage`, `Horror`.
- Age groups: Under 12 (`Under12`), 12–15 (`To15`), 16–17 (`To17`), 18+ (`Adult18Plus`).
- Each scenario replaces the user profile facts while retaining the book catalog facts.
- “Excluded” means a hard restriction or a failure of age compatibility. Failing an optional language, level, length, or format preference simply means that criterion does not match.

## Scenarios

### 1. Adult user with normal preferences

**Input:** Age 18+; genres Science Fiction; interests Technology; language English; reading level Intermediate; length Long; format Print; no rejected content or mandatory criteria.

**Expected matching and suitability:** Genre, interest, language, reading level, length and format matches are derived from facts. B001, B027 and B014 match the selected genre and other criteria; their genre, title-level facts, and database availability are evaluated from the JSON catalog. All books are age-suitable for 18+.

**Expected exclusions:** None.

**Expected recommendations:** At least B001 *Project Hail Mary* and B027 *The Martian* as high matches (genre, interest, language, level, length, format). B014 *Brave New World* is also a high match for genre, interest, language, level, format; its Medium length does not match. Additional books may qualify through related Technology tags, subject to their own criteria.

### 2. User under 12

**Input:** Age Under 12; genres Horror; interests Psychology; language English; format Print; no content rejection.

**Expected matching and suitability:** B029 matches Horror, Psychology, English and Print. It is age 18+ and is not suitable for Under 12. AllAges books remain age-suitable.

**Expected exclusions:** B029 and every book classed 12+, 16+, or 18+ are excluded by age. AllAges records (B007, B015, B017, B021, B028) are not age-excluded.

**Expected recommendations:** B017 *Atomic Habits* is an alternative recommendation: it matches Psychology, English, and Print and is classified AllAges. The Horror title itself is age-excluded.

### 3. User aged 12–15

**Input:** Age 12–15; genre Fantasy; interest Friendship; language English; format Print.

**Expected matching and suitability:** AllAges and Age12Plus books are age-suitable. Age16Plus and Age18Plus books are not. B023, B028 and B015 match Fantasy and Friendship; each also matches English and Print.

**Expected exclusions:** Every book whose age class is not allowed for `To15` is age-excluded. This includes every Age16Plus and Age18Plus record.

**Expected recommendations:** B015 *Percy Jackson & the Olympians: The Lightning Thief*, B023 *The Hobbit*, and B028 *Harry Potter and the Philosopher’s Stone* are high matches. Other eligible books can qualify if they independently reach a threshold.

### 4. User aged 16–17

**Input:** Age 16–17; genre Romance; interest Society; language French; format Ebook.

**Expected matching and suitability:** AllAges, Age12Plus, and Age16Plus classes are suitable. Age18Plus is not. B024 matches Romance, Society, French and Ebook.

**Expected exclusions:** B029 *The Shining* is excluded by age. No other book with a lower age classification is excluded by age.

**Expected recommendations:** B024 *Pride and Prejudice* is an alternative recommendation (four matched criteria; high-match threshold is also met at four, so it is classified high). The 18+ book is never recommended.

### 5. Adult user rejects Horror

**Input:** Age 18+; genre Horror; interests Psychology; language English; format Print; rejected content Horror.

**Expected matching and suitability:** B029 matches genre, interest, language, and Print; age is suitable for an adult.

**Expected exclusions:** B029 is excluded because its `content_tags` include Horror. No match count overrides the exclusion.

**Expected recommendations:** B013 *Thinking, Fast and Slow*, B017 *Atomic Habits*, and B018 *Murder on the Orient Express* are alternatives because each matches Psychology, English, and Print. B029 remains excluded even though it matches Horror and has strong preference support.

### 6. Adult user rejects Violence

**Input:** Age 18+; genre Science Fiction; interest Technology; language English; format Print; rejected content Violence.

**Expected matching and suitability:** The preference matches are derived normally before final eligibility.

**Expected exclusions:** Every book whose JSON `content_tags` contains Violence is excluded: B003, B006, B009, B018, B019, B022, B023, B026, B029, B030, B031, B034, B035, B036, and B037.

**Expected recommendations:** Eligible matching titles such as B001 *Project Hail Mary* and B027 *The Martian* remain candidates; no Violence-tagged title can appear.

### 7. Adult user rejects StrongLanguage

**Input:** Age 18+; genre Literary Fiction; interest Loneliness; language English; format Print; rejected content StrongLanguage.

**Expected matching and suitability:** Any matches are retained as evidence, but they do not cancel a content exclusion.

**Expected exclusions:** B009 *Thirteen Reasons Why*, B014 *Brave New World*, B027 *The Martian*, B031 *Of Mice and Men*, and B036 *To Kill a Mockingbird* are excluded by StrongLanguage tags in the source JSON.

**Expected recommendations:** Eligible books that meet the minimum match count may be recommended; none of those five excluded books may appear.

### 8. Language preference mismatch

**Input:** Age 18+; genre Science Fiction; language Hindi; format Print; mandatory criteria Genre and Language.

**Expected matching and suitability:** Hindi is available for B012, B017, and B025. Those records do not match Science Fiction. Science Fiction books without Hindi have no LanguageMatch.

**Expected exclusions:** None from age/content. Books that fail mandatory Language are ineligible, not `Excluded`.

**Expected recommendations:** None. No Hindi-available book matches Science Fiction, so no book satisfies both mandatory criteria.

### 9. Reading-level mismatch

**Input:** Age 18+; genre Horror; reading level Beginner; language English; format Print; mandatory criteria Genre and Reading level.

**Expected matching and suitability:** B029 matches Horror, English, and Print, but its catalog level is Advanced.

**Expected exclusions:** None from age/content. B029 is ineligible because it misses the mandatory level criterion.

**Expected recommendations:** None. B029 matches Horror but not Beginner; no other book matches Horror.

### 10. Length preference mismatch

**Input:** Age 18+; genre Science Fiction; length Short; language English; format Print; mandatory criteria Genre and Book length.

**Expected matching and suitability:** Science Fiction titles are checked against Short. B001, B003, B014, B026, and B027 are Long or Medium; B006 is Medium.

**Expected exclusions:** No hard exclusions. All Science Fiction candidates fail mandatory length.

**Expected recommendations:** None. No Science Fiction book has Short length.

### 11. Format preference mismatch

**Input:** Age 18+; genre Horror; format Audiobook; language English; mandatory criteria Genre and Format.

**Expected matching and suitability:** B029 matches Horror and English but offers Print and Ebook only.

**Expected exclusions:** None from age/content. B029 is ineligible because it fails mandatory Format.

**Expected recommendations:** None. B029 matches Horror but is not available as an Audiobook; no other book matches Horror.

### 12. No suitable books available

**Input:** Age Under 12; genre Horror; interest Psychology; language English; format Print; reject Horror; mandatory Genre.

**Expected matching and suitability:** B029 matches the preference facts but is age 18+ and has the rejected Horror tag.

**Expected exclusions:** B029 is excluded by both age and content. Remaining age-suitable books do not match Horror.

**Expected recommendations:** Empty; `NoRecommendation(User1)` holds.

### 13. Adult user with no selected preferences

**Input:** Age 18+; all optional preference fields blank; no rejected content; no mandatory criteria.

**Expected matching and suitability:** `NoGenrePreference` and `GenreSatisfied` hold for all books. Optional language, level, length, interest, author, and format matches remain false.

**Expected exclusions:** None.

**Expected recommendations:** None. Only one distinct criterion (GenreCrit via Rule 12) is satisfied, below the two-criterion minimum.

## Execution status

No IDP3 or Docker executable is available in this environment, so these expectations have not been solver-verified here. Run the unified model from the repository root with:

```sh
idp idp/bookwise_complete.txt
```

The Streamlit app writes a user-profile-specific temporary model and runs it with the same `idp` executable. The individual scenario documents and outputs remain the original module-level references.
