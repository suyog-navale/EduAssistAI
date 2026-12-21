"""Local retrieval, extractive summarization and quiz assembly. No network calls."""
import json
import random
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).parent / "data" / "lessons.json"
LESSONS = json.loads(DATA.read_text(encoding="utf-8"))
SUBJECTS = list(dict.fromkeys(x["subject"] for x in LESSONS))

class Tutor:
    def __init__(self, lessons=LESSONS):
        self.lessons = lessons
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([
            f'{x["title"]} {x["title"]} {x["aliases"]} {x["definition"]}' for x in lessons
        ])

    def answer(self, query, subject="All subjects"):
        if not query.strip():
            return None, 0.0
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        choices = [i for i, x in enumerate(self.lessons) if subject == "All subjects" or x["subject"] == subject]
        if not choices:
            return None, 0.0
        best = max(choices, key=lambda i: scores[i])
        score = float(scores[best])
        return (self.lessons[best] if score >= 0.13 else None), score

def summarize(text, count=3):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()]
    if len(sentences) <= count:
        return sentences
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform(sentences)
        center = matrix.mean(axis=0)
        import numpy as np
        relevance = cosine_similarity(matrix, np.asarray(center))[..., 0]
        selected = sorted(sorted(range(len(sentences)), key=lambda i: (-relevance[i], i))[:count])
        return [sentences[i] for i in selected]
    except ValueError:
        return sentences[:count]

def make_quiz(subject, count=5, seed=None):
    rng = random.Random(seed)
    pool = [x for x in LESSONS if subject == "All subjects" or x["subject"] == subject]
    picked = rng.sample(pool, min(count, len(pool)))
    questions = []
    for item in picked:
        distractors = rng.sample([x["title"] for x in LESSONS if x["id"] != item["id"] and x["subject"] == item["subject"]], 3)
        options = [item["title"], *distractors]
        rng.shuffle(options)
        # Remove the answer name where it appears verbatim, so recall is meaningful.
        clue = re.sub(re.escape(item["title"]), "This concept", item["definition"], flags=re.I)
        # Hide aliases that explicitly give away the answer in a definition.
        clue = re.sub(r"\((AI|NLP|MLP|ANN|TF-IDF)\)", "", clue)
        questions.append(dict(id=item["id"], subject=item["subject"], prompt=clue,
                              options=options, answer=item["title"], explanation=item["example"]))
    return questions

def grade(questions, answers):
    return sum(answers.get(q["id"]) == q["answer"] for q in questions)

def recommend(attempts):
    """Prioritize lowest past quiz accuracy; unattempted subjects follow."""
    values = {}
    for item in attempts:
        s = item["subject"]
        if s == "All subjects": continue
        score, total = values.get(s, (0, 0))
        values[s] = (score + item["score"], total + item["total"])
    ranked = sorted(values, key=lambda s: values[s][0] / values[s][1])
    return ranked + [s for s in SUBJECTS if s not in values]
