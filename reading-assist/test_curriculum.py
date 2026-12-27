"""Check the course graph and the model boundary without a network connection."""
from io import BytesIO
import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from assist import DATA
from curriculum import NODES, SOURCES, client_graph, retrieve
from provider import ModelConfig
from service import Selection, answer


class CurriculumTests(unittest.TestCase):
    def test_course_coverage_and_dependency_order(self):
        self.assertEqual(set(NODES), set(DATA))
        self.assertEqual(set(SOURCES), {"base", "in", "id", "th"})
        graph = client_graph()
        for pid, node in NODES.items():
            self.assertIn(node["related"], NODES)
            self.assertEqual(set(node["links"]), set(SOURCES))
            path = graph["paths"][pid]
            self.assertEqual(path[-1], pid)
            self.assertEqual(len(path), len(set(path)))
            for i, key in enumerate(path):
                self.assertTrue(set(NODES[key]["requires"]).issubset(path[:i]))
            for edition, source in SOURCES.items():
                row = retrieve(pid, edition)
                self.assertEqual(row["example"], source["intro"])
                self.assertEqual(row["connection"], node["links"][edition])
                if edition != "base":
                    self.assertTrue(source["url"].startswith("https://"))
        self.assertEqual(graph["paths"]["P03"], ["P01", "P02", "P03"])

    def selection(self, **changes):
        data = dict(courseId="microeconomics", chapterId="opportunity-cost",
                    paragraphId="P03", selectedText=DATA["P03"]["text"], language="en", task="explain")
        return Selection(**{**data, **changes})

    def test_invalid_edition_and_answer_history_are_rejected(self):
        self.assertEqual(self.selection().edition, "base")
        for extra in ({"edition": "other"}, {"records": []}, {"profile": {}}):
            with self.assertRaises(ValidationError):
                self.selection(**extra)

    def payload(self, **changes):
        stub = dict(explanation="示例", translation="Example", references=["P03"])
        response = {"choices": [{"message": {"content": json.dumps(stub)}}]}
        with patch("provider.build_opener") as factory:
            mock_open = factory.return_value.open
            mock_open.return_value = BytesIO(json.dumps(response).encode())
            result = answer(self.selection(**changes), ModelConfig("https://example.invalid", "test", "stub"))
            self.assertEqual(result["source"], "ai")
            self.assertEqual(result["evidence"][0]["quote"], DATA["P03"]["text"])
            request = mock_open.call_args.args[0]
            return json.loads(json.loads(request.data)["messages"][1]["content"])

    def test_examples_are_opt_in_for_whole_paragraphs_only(self):
        self.assertNotIn("teaching_example", self.payload())
        self.assertNotIn("teaching_example", self.payload(edition="in", selectedText="机会成本"))
        for edition in ("in", "id", "th"):
            data = self.payload(edition=edition)
            self.assertEqual(data["teaching_example"], retrieve("P03", edition))
            self.assertEqual(set(data), {"courseId", "chapterId", "paragraphId", "selectedText",
                                        "language", "task", "studentInput", "paragraphs", "teaching_example"})
            self.assertNotIn("P05", data["paragraphs"])
        self.assertIn("teaching_example", self.payload(edition="id", task="check", studentInput="80 元"))

