import os
import tempfile
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class TestUI(unittest.TestCase):
    def test_learning_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            import db
            path=Path(tmp)/"ui.sqlite3"
            # AppTest runs in the same Python process; replace module defaults
            from unittest.mock import patch
            original = {name:getattr(db,name) for name in ("init","log","attempts","counts","save_attempt","reset")}
            from contextlib import ExitStack
            with ExitStack() as stack:
                for name, fn in original.items():
                    stack.enter_context(patch.object(db,name,side_effect=lambda *a,_fn=fn,**kw:_fn(*a,path=path,**kw)))
                app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=20).run()
                self.assertFalse(app.exception)
                self.assertEqual(app.metric[0].value,"24")
                app.sidebar.radio[0].set_value("AI Tutor").run()
                app.chat_input[0].set_value("What is supervised learning?").run()
                self.assertFalse(app.exception)
                self.assertTrue(any("Supervised learning trains" in m.value for m in app.markdown))
                app.sidebar.radio[0].set_value("Notes Studio").run()
                next(b for b in app.button if b.label=="Summarize notes").click().run()
                self.assertFalse(app.exception)
                self.assertTrue(any(x.value=="Key takeaways" for x in app.subheader))
                app.sidebar.radio[0].set_value("Practice Quiz").run()
                next(b for b in app.button if b.label=="Generate quiz").click().run()
                self.assertFalse(app.exception)
                for radio in [r for r in app.radio if r.key != "nav"]:
                    radio.set_value(radio.options[0])
                next(b for b in app.button if b.label=="Submit quiz").click().run()
                self.assertFalse(app.exception)
                self.assertEqual(len(db.attempts()),1)
                app.sidebar.radio[0].set_value("My Progress").run()
                self.assertFalse(app.exception)
                self.assertEqual(app.metric[0].value,"1")
                app.sidebar.radio[0].set_value("Lesson Library").run()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.expander),25) # 24 lessons + sidebar reset
                self.assertEqual(db.counts(),{"summary":1,"tutor":1})

if __name__=="__main__": unittest.main()
