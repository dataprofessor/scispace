"""Run from the repository root with python -m unittest discover -s tests."""
import os
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("app", "replay")]


def response(data):
    result = Mock(status_code=200)
    result.json.return_value = data
    return result


def click(ui, label):
    next(b for b in ui.button if b.label == label).click().run()
    assert not ui.exception, ui.exception


@patch.dict(os.environ, {"SCISPACE_API_KEY": "dummy"})
@patch("requests.request")
class Modes(unittest.TestCase):
    def test_replay(self, http):
        os.environ.pop("SCISPACE_API_KEY")
        for launcher in ("replay/streamlit_app.py", "replay/app.py"):
            with self.subTest(launcher=launcher):
                ui = AppTest.from_file(str(ROOT / launcher), default_timeout=20).run()
                self.assertFalse(ui.exception or ui.error)
                self.assertEqual([m.value for m in ui.metric[:3]], ["100", "43", "43"])
                self.assertEqual(len(ui.radio(key="section").options), 4)
                for value in list(ui.radio(key="section").options):
                    ui.radio(key="section").set_value(value.split(": ")[-1]).run()
                    self.assertFalse(ui.exception or ui.error)
        http.assert_not_called()

    def test_no_key(self, http):
        os.environ.pop("SCISPACE_API_KEY")
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py")).run()
        self.assertIn("SCISPACE_API_KEY", ui.info[0].value)
        http.assert_not_called()

    def test_live(self, http):
        paper = {"id": "new", "published_at": str(date.today()), "title": "New study"}
        output = {"text": "Fresh evidence", "artifacts": [{"id": "file", "name": "report.csv"}]}
        http.side_effect = [
            response({"data": [paper, paper, {"id": "undated"}]}),
            response({"id": "abc"}),
            response({"id": "abc", "status": "running"}),
            response({"id": "abc", "status": "completed", "runs": {"data": [{"output": output}]}}),
            Mock(status_code=200, content=b"column\nvalue"),
        ]
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=10).run()
        http.assert_not_called()
        click(ui, "Run Search")
        self.assertEqual(len(ui.session_state.result["papers"]), 1)
        ui.run()
        click(ui, "Run Task")
        click(ui, "Check status")
        click(ui, "Check status")
        self.assertTrue(any(m.value == "Fresh evidence" for m in ui.markdown))
        click(ui, "Retrieve report.csv")
        ui.run()
        self.assertEqual(
            [c.args[0] for c in http.call_args_list], ["POST", "POST", "GET", "GET", "GET"]
        )
        self.assertIn("New study", http.call_args_list[1].kwargs["json"]["input"]["query"])

    def test_failed_search_does_not_retry_or_replay(self, http):
        http.return_value = Mock(status_code=503)
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py")).run()
        click(ui, "Run Search")
        self.assertTrue(ui.error)
        ui.run()
        self.assertNotIn("result", ui.session_state)
        self.assertEqual(http.call_count, 1)

    def test_practice(self, http):
        os.environ.pop("SCISPACE_API_KEY")
        ui = AppTest.from_file(str(ROOT / "replay/practice.py"), default_timeout=20).run()
        click(ui, "Practice Search")
        self.assertEqual(len(ui.session_state.result["papers"]), 43)
        click(ui, "Practice Task")
        click(ui, "Check status")
        self.assertTrue(any("Simulation complete" in m.value for m in ui.markdown))
        http.assert_not_called()

    def test_failed_replacement_search_clears_previous_papers(self, http):
        paper = {"id": "first", "published_at": str(date.today())}
        http.side_effect = [response({"data": [paper]}), Mock(status_code=503)]
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py")).run()
        click(ui, "Run Search")
        ui.text_input[0].set_value("coffee")
        click(ui, "Run Search")
        self.assertTrue(ui.error)
        ui.run()
        self.assertNotIn("result", ui.session_state)
        self.assertNotIn("Run Task", [b.label for b in ui.button])
        self.assertEqual(http.call_count, 2)

    def test_custom_topic_gets_fresh_question(self, http):
        paper = {"id": "new", "published_at": str(date.today())}
        http.return_value = response({"data": [paper]})
        ui = AppTest.from_file(str(ROOT / "app/streamlit_app.py")).run()
        click(ui, "Run Search")
        self.assertIn("5 MPa", ui.text_area[0].value)
        ui.text_area[0].set_value("Old question").run()
        ui.text_input[0].set_value("coffee")
        click(ui, "Run Search")
        self.assertIn("research gaps", ui.text_area[0].value)
        self.assertNotIn("pressure", ui.text[0].value)
        self.assertEqual(http.call_count, 2)
