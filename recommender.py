"""ML recommender with explainability (XAI).

Uses scikit-learn TF-IDF over each tool's name + description + tags,
then cosine similarity against the user's free-text need.
The explanation is the overlap of the user's words with the tool's
top TF-IDF terms -- a simple, honest XAI signal: it shows *why*
a tool was recommended, instead of just a score.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _corpus(tools):
    return [
        f"{t['name']} {t['description']} {t['tags']} {t['category']}"
        for t in tools
    ]


def recommend(tools, query, top_n=5):
    """Return [(tool, score, matched_terms), ...] ranked by similarity."""
    if not query.strip() or not tools:
        return []
    corpus = _corpus(tools)
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(corpus + [query])
    scores = cosine_similarity(tfidf[-1], tfidf[:-1])[0]
    terms = vectorizer.get_feature_names_out()
    query_terms = {w.lower() for w in query.split() if len(w) > 2}

    ranked = []
    for tool, score in sorted(
        zip(tools, scores), key=lambda pair: pair[1], reverse=True
    )[:top_n]:
        text = f"{tool['name']} {tool['description']} {tool['tags']}".lower()
        matched = sorted({w for w in query_terms if w in text})
        # Fall back to the tool's own top TF-IDF terms when there is
        # no literal word overlap (e.g. synonyms).
        if not matched:
            idx = tools.index(tool)
            row = tfidf[idx].toarray()[0]
            top = row.argsort()[-3:][::-1]
            matched = [terms[i] for i in top if row[i] > 0]
        ranked.append((tool, float(score), matched))
    return ranked
