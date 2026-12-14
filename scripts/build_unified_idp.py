"""Generate the unified IDP3 structure and theory from the canonical JSON catalog.

Run from the repository root with ``python scripts/build_unified_idp.py``.
The rule definitions live in idp/bookwise_complete.txt; this generator keeps its
book facts synchronized with the three source datasets.
"""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ident(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return "".join(part[:1].upper() + part[1:] for part in re.split(r"[^A-Za-z0-9]+", value) if part)


def tag_ident(value: str) -> str:
    # Horror is also a Genre constant; type-specific suffixes avoid an IDP symbol collision.
    return {"Horror": "HorrorTag", "Violence": "ViolenceTag", "StrongLanguage": "StrongLanguageTag"}[value]


def load_catalog() -> list[dict]:
    books = []
    for path in sorted((ROOT / "database").glob("books_*.json")):
        books.extend(json.loads(path.read_text(encoding="utf-8")))
    ids = [book["book_id"] for book in books]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate book IDs found in database/books_*.json")
    if len(books) != 37:
        raise ValueError(f"Expected 37 books, found {len(books)}")
    return books


def fact_block(name: str, pairs: list[tuple[str, str]]) -> str:
    values = ";\n        ".join(f"({a},{b})" for a, b in pairs)
    return f"    {name} = {{{'\n        ' + values if values else ''}}}\n"


def declarations(names: list[str], typ: str) -> str:
    return "\n".join(f"    {name} : {typ}" for name in names)


def main() -> None:
    books = load_catalog()
    genres = sorted({v for b in books for v in b["genres"]})
    interests = sorted({v for b in books for v in b["interests"]} | {
        "Technology", "Education", "Mental Health", "Self-discovery",
        "Depression", "Loneliness", "Alienation", "Melancholy", "Bullying", "Solitude", "Psychology",
        "Identity", "Purpose", "Personal Growth", "Creativity",
        "Engineering", "Artificial Life", "Space Mission", "Surveillance", "Biology", "Economics",
        "Science", "Writing Advice",
    })
    authors = sorted({v for b in books for v in b["authors"]})
    users = ["User1"]
    criteria = ["GenreCrit", "InterestCrit", "AuthorCrit", "LanguageCrit", "LevelCrit", "LengthCrit", "FormatCrit"]
    genre_ids = sorted({ident(v) for v in genres})
    interest_ids = sorted({ident(v) for v in interests})
    author_ids = sorted({ident(v) for v in authors})
    book_ids = sorted(b["book_id"] for b in books)
    languages = sorted({v for b in books for v in b["languages"]})
    levels = sorted({b["reading_level"] for b in books})
    lengths = sorted({b["length"] for b in books})
    formats = sorted({v for b in books for v in b["formats"]})
    tags = ["Horror", "StrongLanguage", "Violence"]
    tag_to_broad = {
        "Engineering": "Technology", "Artificial Life": "Technology", "Space Mission": "Technology", "Surveillance": "Technology",
        "Biology": "Education", "Economics": "Education", "Science": "Education", "Writing Advice": "Education",
        "Depression": "Mental Health", "Loneliness": "Mental Health", "Alienation": "Mental Health", "Melancholy": "Mental Health",
        "Bullying": "Mental Health", "Solitude": "Mental Health", "Psychology": "Mental Health",
        "Identity": "Self-discovery", "Purpose": "Self-discovery", "Personal Growth": "Self-discovery", "Creativity": "Self-discovery",
    }
    ageclass = {"All ages": "AllAges", "12+": "Age12Plus", "16+": "Age16Plus", "18+": "Age18Plus"}
    book_rel = {
        "HasGenre": [(b["book_id"], ident(g)) for b in books for g in b["genres"]],
        "HasInterest": [(b["book_id"], ident(i)) for b in books for i in b["interests"]],
        "WrittenBy": [(b["book_id"], ident(a)) for b in books for a in b["authors"]],
        "AvailableIn": [(b["book_id"], ident(l)) for b in books for l in b["languages"]],
        "BookLevel": [(b["book_id"], ident(b["reading_level"])) for b in books],
        "BookLength": [(b["book_id"], ident(b["length"])) for b in books],
        "AvailableInFormat": [(b["book_id"], ident(f)) for b in books for f in b["formats"]],
        "BookAgeClass": [(b["book_id"], ageclass[b["age_suitability"]]) for b in books],
        "HasContentTag": [(b["book_id"], tag_ident(t)) for b in books for t in b["content_tags"]],
        "RelatedTopic": [(ident(t), ident(i)) for t, i in tag_to_broad.items()],
    }

    vocab = f'''// BookWise unified IDP3 model — Rules 1–36.
// Book facts are generated from database/books_*.json by scripts/build_unified_idp.py.
// User fact assignments below are the runtime input surface used by the Streamlit app.

vocabulary V {{
    type User
    type Book
    type Genre
    type Interest
    type Author
    type Language
    type ReadingLevel
    type LengthCategory
    type Format
    type AgeGroup
    type AgeClass
    type ContentTag
    type Criterion
    type Count isa int

{declarations(genre_ids, 'Genre')}
{declarations(interest_ids, 'Interest')}
{declarations(author_ids, 'Author')}
{declarations([ident(x) for x in languages], 'Language')}
{declarations([ident(x) for x in levels], 'ReadingLevel')}
{declarations([ident(x) for x in lengths], 'LengthCategory')}
{declarations([ident(x) for x in formats], 'Format')}
{declarations(['Under12', 'To15', 'To17', 'Adult18Plus'], 'AgeGroup')}
{declarations(['AllAges', 'Age12Plus', 'Age16Plus', 'Age18Plus'], 'AgeClass')}
{declarations([tag_ident(x) for x in tags], 'ContentTag')}
{declarations(criteria, 'Criterion')}

    LikesGenre(User, Genre)
    PrimaryGenre(User, Genre)
    LikesInterest(User, Interest)
    PrefersAuthor(User, Author)
    HasGenre(Book, Genre)
    HasInterest(Book, Interest)
    WrittenBy(Book, Author)
    RelatedTopic(Interest, Interest)
    GenreMatch(User, Book)
    MatchedGenre(User, Book, Genre)
    GenreMatchCount(User, Book) : Count
    PrimaryGenreMatch(User, Book)
    SecondaryGenreMatch(User, Book)
    MultiGenreMatch(User, Book)
    MatchedInterest(User, Book, Interest)
    InterestMatch(User, Book)
    InterestMatchCount(User, Book) : Count
    MultiInterestMatch(User, Book)
    MatchedAuthor(User, Book, Author)
    AuthorMatch(User, Book)
    MultiAuthorMatch(User, Book)
    AuthorGenreMatch(User, Book)
    NoGenrePreference(User)
    GenreSatisfied(User, Book)

    PrefersLanguage(User, Language)
    AvailableIn(Book, Language)
    ReadingLevelOf(User, ReadingLevel)
    BookLevel(Book, ReadingLevel)
    PrefersLength(User, LengthCategory)
    BookLength(Book, LengthCategory)
    PrefersFormat(User, Format)
    AvailableInFormat(Book, Format)
    UserAgeGroup(User, AgeGroup)
    BookAgeClass(Book, AgeClass)
    AgeClassAllows(AgeClass, AgeGroup)
    RejectsContent(User, ContentTag)
    HasContentTag(Book, ContentTag)
    LanguageMatch(User, Book)
    LevelMatch(User, Book)
    LengthMatch(User, Book)
    FormatMatch(User, Book)
    AgeSuitable(User, Book)
    ContentExcluded(User, Book)

    HasRead(User, Book)
    DislikesBook(User, Book)
    DislikesGenre(User, Genre)
    ExcludesAuthor(User, Author)
    MandatoryCriterion(User, Criterion)
    ExcludedByRead(User, Book)
    ExcludedByDislikedBook(User, Book)
    ExcludedByGenre(User, Book)
    ExcludedByAuthor(User, Book)
    Excluded(User, Book)
    CriterionMatched(User, Book, Criterion)
    MandatorySatisfied(User, Book)
    Eligible(User, Book)
    MatchCount(User, Book) : Count
    MeetsMinThreshold(User, Book)
    MeetsHighThreshold(User, Book)
    HighMatchRecommendation(User, Book)
    AlternativeRecommendation(User, Book)
    Recommended(User, Book)
    RecommendationReason(User, Book, Criterion)
    NoRecommendation(User)
}}

'''
    structure = f'''structure S : V {{
    User = {{{'; '.join(users)}}}
    Book = {{{'; '.join(book_ids)}}}
    Genre = {{{'; '.join(genre_ids)}}}
    Interest = {{{'; '.join(interest_ids)}}}
    Author = {{{'; '.join(author_ids)}}}
    Language = {{{'; '.join(ident(x) for x in languages)}}}
    ReadingLevel = {{{'; '.join(ident(x) for x in levels)}}}
    LengthCategory = {{{'; '.join(ident(x) for x in lengths)}}}
    Format = {{{'; '.join(ident(x) for x in formats)}}}
    AgeGroup = {{Under12; To15; To17; Adult18Plus}}
    AgeClass = {{AllAges; Age12Plus; Age16Plus; Age18Plus}}
    ContentTag = {{{'; '.join(tag_ident(x) for x in tags)}}}
    Criterion = {{{'; '.join(criteria)}}}
    Count = {{0..7}}

'''
    for c in genre_ids + interest_ids + author_ids + [ident(x) for x in languages + levels + lengths + formats] + [tag_ident(x) for x in tags] + criteria + ["Under12", "To15", "To17", "Adult18Plus", "AllAges", "Age12Plus", "Age16Plus", "Age18Plus"]:
        structure += f"    {c} = {c}\n"
    structure += "\n    // Runtime user inputs: replace these empty assignments in the generated run file.\n"
    for name in ["LikesGenre", "PrimaryGenre", "LikesInterest", "PrefersAuthor", "PrefersLanguage", "ReadingLevelOf", "PrefersLength", "PrefersFormat", "RejectsContent", "HasRead", "DislikesBook", "DislikesGenre", "ExcludesAuthor", "MandatoryCriterion"]:
        structure += f"    {name} = {{}}\n"
    structure += "    UserAgeGroup = {(User1,Adult18Plus)}\n\n"
    for name, pairs in book_rel.items():
        structure += fact_block(name, pairs)
    structure += '''
    AgeClassAllows = {
        (AllAges,Under12); (AllAges,To15); (AllAges,To17); (AllAges,Adult18Plus);
        (Age12Plus,To15); (Age12Plus,To17); (Age12Plus,Adult18Plus);
        (Age16Plus,To17); (Age16Plus,Adult18Plus);
        (Age18Plus,Adult18Plus)
    }
}

theory T : V {
    // Data integrity retained from the Rules 1–12 model.
    !b : ?g : HasGenre(b,g).
    !b : ?a : WrittenBy(b,a).

    // Rules 1–4: genres and primary-genre handling.
    !u b : GenreMatch(u,b) <=> (?g : LikesGenre(u,g) & HasGenre(b,g)).
    !u b g : MatchedGenre(u,b,g) <=> (LikesGenre(u,g) & HasGenre(b,g)).
    !u[User] b[Book] : GenreMatchCount(u,b) = #{g[Genre] : MatchedGenre(u,b,g)}.
    !u g : PrimaryGenre(u,g) => LikesGenre(u,g).
    !u g h : (PrimaryGenre(u,g) & PrimaryGenre(u,h)) => g = h.
    !u b : PrimaryGenreMatch(u,b) <=> (?g : PrimaryGenre(u,g) & HasGenre(b,g)).
    !u b : SecondaryGenreMatch(u,b) <=> (GenreMatch(u,b) & ~PrimaryGenreMatch(u,b)).
    !u b : MultiGenreMatch(u,b) <=> (?g1 g2 : g1 ~= g2 & MatchedGenre(u,b,g1) & MatchedGenre(u,b,g2)).

    // Rules 5–8: direct and taxonomy-based interest matches, counted by distinct interest.
    !u b i : MatchedInterest(u,b,i) <=> (LikesInterest(u,i) & (HasInterest(b,i) | (?t : HasInterest(b,t) & RelatedTopic(t,i)))).
    !u b : InterestMatch(u,b) <=> (?i : MatchedInterest(u,b,i)).
    !u[User] b[Book] : InterestMatchCount(u,b) = #{i[Interest] : MatchedInterest(u,b,i)}.
    !u b : MultiInterestMatch(u,b) <=> (?i1 i2 : i1 ~= i2 & MatchedInterest(u,b,i1) & MatchedInterest(u,b,i2)).
    !u b : (LikesInterest(u,Technology) & (?t : HasInterest(b,t) & RelatedTopic(t,Technology))) => MatchedInterest(u,b,Technology).
    !u b : (LikesInterest(u,Education) & (?t : HasInterest(b,t) & RelatedTopic(t,Education))) => MatchedInterest(u,b,Education).

    // Rules 9–11: preferred authors and author/genre combination.
    !u b : AuthorMatch(u,b) <=> (?a : PrefersAuthor(u,a) & WrittenBy(b,a)).
    !u b a : MatchedAuthor(u,b,a) <=> (PrefersAuthor(u,a) & WrittenBy(b,a)).
    !u b : MultiAuthorMatch(u,b) <=> (?a1 a2 : a1 ~= a2 & MatchedAuthor(u,b,a1) & MatchedAuthor(u,b,a2)).
    !u b : AuthorGenreMatch(u,b) <=> (AuthorMatch(u,b) & GenreMatch(u,b)).

    // Rule 12: an empty genre preference is treated as a satisfied criterion.
    !u : NoGenrePreference(u) <=> ~(?g : LikesGenre(u,g)).
    !u b : GenreSatisfied(u,b) <=> (GenreMatch(u,b) | NoGenrePreference(u)).

    // Rules 13–14: a match on any selected language.
    !u b : LanguageMatch(u,b) <=> (?l : PrefersLanguage(u,l) & AvailableIn(b,l)).
    // Rules 15–17: general reading-level equality (including Beginner and Advanced).
    !u b : LevelMatch(u,b) <=> (?r : ReadingLevelOf(u,r) & BookLevel(b,r)).
    // Rules 18–20: general length equality (including Short and Long).
    !u b : LengthMatch(u,b) <=> (?k : PrefersLength(u,k) & BookLength(b,k)).
    // Rule 24: any selected format that the book supports.
    !u b : FormatMatch(u,b) <=> (?f : PrefersFormat(u,f) & AvailableInFormat(b,f)).

    // Rules 21–22: age suitability and exactly one age class per book.
    !u : ?g : UserAgeGroup(u,g).
    !u g h : (UserAgeGroup(u,g) & UserAgeGroup(u,h)) => g = h.
    !b : ?c : BookAgeClass(b,c).
    !b c d : (BookAgeClass(b,c) & BookAgeClass(b,d)) => c = d.
    !u b : AgeSuitable(u,b) <=> (?g c : UserAgeGroup(u,g) & BookAgeClass(b,c) & AgeClassAllows(c,g)).
    // Rule 23: rejected tags and age incompatibility are hard exclusions.
    !u b : ContentExcluded(u,b) <=> ((?t : RejectsContent(u,t) & HasContentTag(b,t)) | (?g c : UserAgeGroup(u,g) & BookAgeClass(b,c) & ~AgeClassAllows(c,g))).

    // Rules 25–28: hard exclusions; Rule 29: mandatory criteria and eligibility.
    {
        // Rule 25: previously read.
        !u b : ExcludedByRead(u,b) <- HasRead(u,b).
        // Rule 26: explicitly disliked book.
        !u b : ExcludedByDislikedBook(u,b) <- DislikesBook(u,b).
        // Rule 27: any disliked genre on the book.
        !u b : ExcludedByGenre(u,b) <- ?g : DislikesGenre(u,g) & HasGenre(b,g).
        // Rule 28: any excluded author of the book.
        !u b : ExcludedByAuthor(u,b) <- ?a : ExcludesAuthor(u,a) & WrittenBy(b,a).
        !u b : Excluded(u,b) <- ExcludedByRead(u,b).
        !u b : Excluded(u,b) <- ExcludedByDislikedBook(u,b).
        !u b : Excluded(u,b) <- ExcludedByGenre(u,b).
        !u b : Excluded(u,b) <- ExcludedByAuthor(u,b).
        !u b : Excluded(u,b) <- ContentExcluded(u,b).
        // Rule 29: map upstream matches to criteria and check all mandatory criteria.
        !u b : CriterionMatched(u,b,GenreCrit) <- GenreSatisfied(u,b).
        !u b : CriterionMatched(u,b,InterestCrit) <- InterestMatch(u,b).
        !u b : CriterionMatched(u,b,AuthorCrit) <- AuthorMatch(u,b).
        !u b : CriterionMatched(u,b,LanguageCrit) <- LanguageMatch(u,b).
        !u b : CriterionMatched(u,b,LevelCrit) <- LevelMatch(u,b).
        !u b : CriterionMatched(u,b,LengthCrit) <- LengthMatch(u,b).
        !u b : CriterionMatched(u,b,FormatCrit) <- FormatMatch(u,b).
        !u b : MandatorySatisfied(u,b) <- !c : MandatoryCriterion(u,c) => CriterionMatched(u,b,c).
        !u b : Eligible(u,b) <- ~Excluded(u,b) & MandatorySatisfied(u,b).

        // Rules 30–31: minimum threshold and distinct criterion count.
        !u[User] b[Book] n[Count] : MatchCount(u,b) = n <- n = #{c[Criterion] : CriterionMatched(u,b,c)}.
        !u b : MeetsMinThreshold(u,b) <- MatchCount(u,b) >= 2.
        // Rule 33: high-match threshold and recommendation.
        !u b : MeetsHighThreshold(u,b) <- MatchCount(u,b) >= 4.
        !u b : MeetsHighThreshold(u,b) <- MatchCount(u,b) >= 3 & PrimaryGenreMatch(u,b).
        !u b : HighMatchRecommendation(u,b) <- Eligible(u,b) & MeetsHighThreshold(u,b).
        // Rule 34: alternatives only when no high-match recommendation exists.
        !u b : AlternativeRecommendation(u,b) <- Eligible(u,b) & MeetsMinThreshold(u,b) & ~MeetsHighThreshold(u,b) & ~(?b2 : HighMatchRecommendation(u,b2)).
        // Rule 32: final recommendation condition.
        !u b : Recommended(u,b) <- HighMatchRecommendation(u,b).
        !u b : Recommended(u,b) <- AlternativeRecommendation(u,b).
        // Rules 35–36: criterion explanations and explicit no-result outcome.
        !u b c : RecommendationReason(u,b,c) <- Recommended(u,b) & CriterionMatched(u,b,c).
        !u : NoRecommendation(u) <- ~(?b : Recommended(u,b)).
    }
}

procedure main() {
    model = modelexpand(T, S)
    printmodels(model)
}
'''
    (ROOT / "idp" / "bookwise_complete.txt").write_text(vocab + structure, encoding="utf-8")
    demo_path = ROOT / "demo.html"
    demo = demo_path.read_text(encoding="utf-8")
    payload = json.dumps(books, ensure_ascii=False, separators=(",", ":"))
    demo, count = re.subn(r"const BOOKS = .*?;(\s*const TAXONOMY\s*=)", lambda m: f"const BOOKS = {payload};{m.group(1)}", demo, count=1, flags=re.DOTALL)
    if count != 1:
        raise ValueError("demo.html is missing its BOOKS data assignment")
    demo_path.write_text(demo, encoding="utf-8")
    print(f"Generated idp/bookwise_complete.txt with {len(books)} unique books.")


if __name__ == "__main__":
    main()
