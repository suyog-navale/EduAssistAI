import tempfile
import unittest
from pathlib import Path
from engine import Tutor, LESSONS, SUBJECTS, summarize, make_quiz, grade, recommend
import db

class TestEngine(unittest.TestCase):
    def setUp(self): self.tutor=Tutor()
    def test_retrieval(self):
        for query, expected in [("What is supervised learning?", "supervised"),("Explain Python loops","loops"),("What is tokenization?","tokens"),("What is overfitting?","overfitting"),("What is prompt engineering?","prompt")]:
            self.assertEqual(self.tutor.answer(query)[0]["id"],expected)
    def test_unknown(self): self.assertIsNone(self.tutor.answer("volcano sushi penguin")[0])
    def test_blank(self): self.assertIsNone(self.tutor.answer(" ")[0])
    def test_filter(self): self.assertEqual(self.tutor.answer("python loops","Python")[0]["subject"],"Python")
    def test_summary(self):
        text="AI learns patterns. Python uses functions. Models learn from data. Evaluation measures accuracy."
        points=summarize(text,2)
        self.assertEqual(len(points),2)
        self.assertTrue(all(p in text for p in points))
    def test_short_summary(self): self.assertEqual(summarize("One sentence.",3),["One sentence."])
    def test_quiz(self):
        for subject in SUBJECTS+["All subjects"]:
            quiz=make_quiz(subject,3,seed=7)
            self.assertEqual(len(quiz),3)
            for question in quiz:
                self.assertEqual(len(set(question["options"])),4)
                self.assertIn(question["answer"],question["options"])
            self.assertEqual(grade(quiz,{q["id"]:q["answer"] for q in quiz}),3)
            self.assertEqual(grade(quiz,{}),0)
    def test_recommend(self):
        self.assertEqual(recommend([{"subject":"Python","score":1,"total":3},{"subject":"Deep Learning","score":3,"total":3}])[0],"Python")
    def test_db(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.sqlite3"
            db.init(path)
            db.save_attempt("abc","Python",2,3,path)
            db.save_attempt("abc","Python",2,3,path)
            db.log("tutor","Python",path)
            self.assertEqual(len(db.attempts(path)),1)
            self.assertEqual(db.counts(path),{"tutor":1})
            db.reset(path)
            self.assertEqual(db.attempts(path),[])
            self.assertEqual(db.counts(path),{})

if __name__=="__main__": unittest.main()
