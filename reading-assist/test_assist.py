import unittest
from assist import DATA, explain


class TestSample(unittest.TestCase):
    def test_languages(self):
        for i in range(1, 7):
            pid = f"P{i:02}"
            for lang in ("zh", "en", "id", "vi"):
                response = explain(pid, DATA[pid]["text"][:5], lang)
                self.assertTrue(response["result"]["translation"])
                self.assertEqual(response["evidence"][0]["quote"], DATA[pid]["text"])

    def test_reference(self):
        result = explain("P04", "也无法同时做这两份工作", "en")
        self.assertEqual(result["evidence"][1]["paragraphId"], "P02")

    def test_invalid(self):
        for pid, text in [("P01", " "), ("P07", "test"), ("P03", "助教岗位已经取消")]:
            with self.assertRaises(ValueError):
                explain(pid, text, "en")
