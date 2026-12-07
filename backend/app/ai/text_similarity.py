"""Small standard-library TF-IDF helper for short project and profile text."""
import math
import re
from collections import Counter

_STOP_WORDS = set("a an and are as at be by for from in into is it of on or that the their this to with your you we our can could should will would build create make use using app web application platform project campus student students user users system simple help about which who where when they them has have not no more most less than then so if".split())
_TOKEN = re.compile(r"(?u)\b\w\w+\b")


def _terms(text: str) -> Counter:
    words = [word for word in _TOKEN.findall(text.lower()) if word not in _STOP_WORDS]
    terms = Counter(words)
    terms.update(f"{a} {b}" for a, b in zip(words, words[1:]))
    return terms


def tfidf_similarities(query: str, documents: list[str]) -> list[float]:
    """Return cosine similarity between one query and each document."""
    if not documents:
        return []
    vectors = [_terms(query)] + [_terms(document) for document in documents]
    # Count each term at most once per document for IDF.
    document_frequency = Counter(term for vector in vectors for term in vector.keys())
    doc_count = len(vectors)
    idf = {term: math.log((1 + doc_count) / (1 + count)) + 1 for term, count in document_frequency.items()}

    def weighted(vector: Counter) -> dict[str, float]:
        values = {term: (1 + math.log(count)) * idf[term] for term, count in vector.items()}
        norm = math.sqrt(sum(value * value for value in values.values()))
        return {term: value / norm for term, value in values.items()} if norm else {}

    query_vector = weighted(vectors[0])
    return [
        sum(value * doc_vector.get(term, 0.0) for term, value in query_vector.items())
        for doc_vector in map(weighted, vectors[1:])
    ]
