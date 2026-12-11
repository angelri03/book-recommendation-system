## Suitability rules (Person 2: Rules 13–24)

The suitability module represents practical reading requirements alongside the group's preference criteria. It covers language availability, reading level, preferred length, age suitability, rejected content, and available format. Book-specific facts for records B021–B030 are taken from `database/books_kabir.json` and represented in the IDP structure.

The model separates soft matching evidence from hard eligibility. Language, reading level, length, and format each derive a match predicate when a selected preference is supported by a book. Multiple accepted languages and formats are handled with existential matching: one shared value is enough. An omitted optional preference produces no corresponding match fact, and does not itself exclude the book.

Age suitability is determined by the `AgeClassAllows` compatibility table. Every dataset book has exactly one age class. The model derives `Excluded` when a book has content the user rejected or its age class is not allowed for the user's declared age group. Therefore several soft matches cannot override a content restriction or age incompatibility.

The Streamlit interface collects multiple preferred languages, a reading level, preferred length categories, multiple formats, age group, and content restrictions. It formats selections as IDP structure facts; the matching and exclusion rules remain in IDP rather than Python.

The available workspace did not include the shared Angel and Arjun modules or a full application entry point. The current model is self-contained for Person 2's ten records. Merge its vocabulary and facts into the team's agreed shared vocabulary when the other contributions are available. Solver output remains to be recorded: this environment did not have an IDP executable installed, so the two documented scenarios have expected conclusions but no actual solver output yet.
