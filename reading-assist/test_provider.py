import json
import os
import unittest
from io import BytesIO
from unittest.mock import patch

from main import Selection, assist


@patch.dict(os.environ, EARTHMATE_MODEL="test", EARTHMATE_API_KEY="test",
            EARTHMATE_BASE_URL="https://example.invalid/v1")
class TestProvider(unittest.TestCase):
    @patch("provider.build_opener")
    def test_check(self, opener):
        request = Selection(courseId="microeconomics", chapterId="opportunity-cost",
                            task="check", studentInput="80", selectedText="50",
                            paragraphId="P05", language="en")
        for refs in [["P05"], ["P07"], ["P05", "P06"], ["P02"]]:
            content = json.dumps(dict(explanation="50", translation="50", references=refs))
            reply = {"choices": [{"message": {"content": content}}]}
            opener.return_value.open.return_value = BytesIO(json.dumps(reply).encode())
            result = assist(request)
            if refs == ["P05"]:
                self.assertEqual(result["source"], "ai")
                self.assertIn("50", result["evidence"][0]["quote"])
            else:
                self.assertEqual(result["source"], "mock")
                self.assertFalse(result["evaluated"])
        opener.return_value.open.side_effect = TimeoutError()
        self.assertFalse(assist(request)["evaluated"])
