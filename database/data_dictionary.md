# Data dictionary — rules 1–12

| Term            | Book fact (IDP)               | User preference (IDP)           | Meaning                                                      |
|-----------------|-------------------------------|---------------------------------|--------------------------------------------------------------|
| Genre           | `HasGenre(Book, Genre)`       | `LikesGenre(User, Genre)`       | A book has one or more genres; a user may like zero or more. |
| Primary genre   | —                             | `PrimaryGenre(User, Genre)`     | Optional; at most one, and it must also be a liked genre.    |
| Secondary genre | —                             | every other liked genre         | A match on these counts less than a primary-genre match.     |
| Interest        | `HasInterest(Book, Interest)` | `LikesInterest(User, Interest)` | Topic or theme of the book, e.g. Loneliness, Politics.       |
| Author          | `WrittenBy(Book, Author)`     | `PrefersAuthor(User, Author)`   | Full name; a co-written book lists every author.             |

Every user preference is optional. A blank field never excludes a book (rule 12).

**Genres in the dataset:** Adventure, Classic, Dystopian, Fantasy, Fiction, Gothic, Horror, Literary Fiction, Mystery, Nonfiction, Philosophical, Poetry, Political Fiction, Romance, Satire, Science Fiction, Thriller, Young Adult.

## Broad interests

A broad interest matches any book tagged with one of its related topics (`RelatedTopic` facts).

| Broad interest | Related tags                                                                   | Rule |
|----------------|--------------------------------------------------------------------------------|------|
| Technology     | Technology, Engineering, Artificial Life, Space Mission, Surveillance          | 7    |
| Education      | Biology, Economics, Science, Writing Advice                                    | 8    |
| Mental Health  | Depression, Loneliness, Alienation, Melancholy, Bullying, Solitude, Psychology | 5    |
| Self-discovery | Identity, Purpose, Personal Growth, Creativity                                 | 5    |

## JSON → IDP names

JSON labels become IDP names with spaces, punctuation and accents removed. For example, "Science Fiction" becomes `ScienceFiction` and "Antoine de Saint-Exupéry" becomes `AntoineDeSaintExupery`.
`idp_id` in `app/preferences.py` does this conversion; use the same spelling everywhere.
