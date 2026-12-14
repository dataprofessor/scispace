"""Offline checks for saved editions, client inputs and generated examples."""
import contextlib
import hashlib
import io
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / name) for name in ("app", "replay")]
import brief_examples
import evidence_views
import gap_map
import hub_store
from scispace_api import select_papers, task_body


class Inputs(unittest.TestCase):
    def test_dates_and_duplicates(self):
        entries = [
            {"id": str(i), "published_at": day, "doi": doi}
            for i, (day, doi) in enumerate(
                [
                    ("2026-06-17", "A"),
                    ("2026-07-17", "a"),
                    ("2026-12-13", None),
                    ("2026-06-16", None),
                    ("2026-12-14", None),
                    (None, None),
                    ("2026-09-99", None),
                ]
            )
        ]
        rows = select_papers(entries, date(2026, 6, 17), date(2026, 12, 13))
        self.assertEqual([r["id"] for r in rows], ["0", "2"])

    def test_pressure_guidance_is_specific_to_stack_pressure(self):
        for question in ("How was blood pressure measured?", "How does air pressure vary?"):
            self.assertNotIn("cycling pressure", task_body(question, [])["input"]["query"])
        for question in ("Stack pressure during cycling?", "What stack-pressure limits apply?"):
            self.assertIn("cycling pressure", task_body(question, [])["input"]["query"])

    def test_long_prompt_preserves_short_abstract(self):
        rows = [{"id": i, "title": "Study", "summary": "x" * 1500} for i in range(43)]
        rows[0]["summary"] = "Short but useful"
        prompt = task_body("What changed?", rows)["input"]["query"]
        self.assertLessEqual(len(prompt), 25000)
        self.assertIn("Short but useful", prompt)
        self.assertEqual(len(rows[1]["summary"]), 1500)


class Replay(unittest.TestCase):
    def test_recordings(self):
        folders = hub_store.available("brief")
        self.assertEqual(len(folders), 3)
        for folder in folders:
            days = hub_store.read(folder / "settings.json")["days"]
            with self.subTest(days=days):
                manifest = hub_store.read(folder / "manifest.json")
                for name, expected in manifest["checksums"].items():
                    self.assertEqual(
                        hashlib.sha256((folder / name).read_bytes()).hexdigest(), expected
                    )
                task = hub_store.read(folder / "task.json")
                self.assertEqual(task["status"], "completed")
                self.assertEqual(task["id"], f"demo-{days}")
                table = evidence_views.saved_table(folder, "brief" if days == 90 else "expanded")
                self.assertEqual(len(table), {90: 5, 120: 19, 180: 43}[days])
                groups, n = gap_map.coverage(table)
                self.assertEqual(n, {90: 3, 120: 11, 180: 29}[days])
                if days == 180:
                    self.assertEqual(sum(row["flags"][3] for row in groups["Pouch"]), 1)
                    self.assertFalse(manifest["terminal_event"])
                for event in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines():
                    self.assertEqual(set(json.loads(event)), {"seq", "method"})

    def test_teaching_data_excludes_raw_inputs(self):
        for p in hub_store.ROOT.rglob("*.json"):
            text = p.read_text(encoding="utf-8")
            self.assertNotRegex(
                text, r'(?i)"(abstract|tldr|summary|request_id|scope_id|task_id)"\s*:'
            )
            if p.name == "create-request.json":
                self.assertNotIn('"Summary":', json.loads(text)["input"]["query"])

    @patch("requests.sessions.Session.request", side_effect=AssertionError("Network disabled"))
    def test_generated_examples(self, http):
        for folder in hub_store.available("brief"):
            days = hub_store.read(folder / "settings.json")["days"]
            examples = [
                brief_examples.example(folder),
                brief_examples.example(folder, True),
                brief_examples.gap_example(folder, []),
            ]
            for group in ("Original search", "Expanded 90-day search", "New papers only"):
                examples.append(brief_examples.search_example(folder, days, group, "All dates", ""))
            for code in examples:
                with contextlib.chdir(ROOT / "replay"), contextlib.redirect_stdout(io.StringIO()):
                    exec(compile(code, "<offline example>", "exec"), {})
        http.assert_not_called()
