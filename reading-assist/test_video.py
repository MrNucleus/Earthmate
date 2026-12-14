import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO
import bailian
import reader


class VideoTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(bailian, "CACHE", Path(tmp.name)))

    @patch("bailian.request")
    def test_preview(self, api):
        self.assertEqual(bailian.run(""), "PREVIEW")
        api.assert_not_called()
        self.assertEqual(reader.campus().path.name, "campus-demo.mp4")
        self.assertFalse(bailian.paths()[0]["parameters"]["audio"])

    @patch("bailian.request")
    def test_resume(self, api):
        api.side_effect = [{"task_id":"abc"}, {"task_status":"RUNNING"},
                           {"task_status":"SUCCEEDED","video_url":"https://test.aliyuncs.com/output"}]
        self.assertEqual(bailian.run("test", True, 1), "PAUSED")
        with patch("bailian.build_opener") as opener:
            stream = BytesIO(b"\x00\x00\x00\x10ftypisom0000")
            stream.headers = {}
            opener.return_value.open.return_value = stream
            self.assertEqual(bailian.run("test"), "READY")
        self.assertTrue(reader.available()["ready"])
        self.assertEqual(reader.campus().path, bailian.paths()[2])
        self.assertEqual(reader.campus().media_type, "video/mp4")
        self.assertEqual(bailian.run("test", True), "CACHED")
        self.assertEqual(api.call_count, 3)
        self.assertEqual(api.call_args.kwargs["task"], "abc")

    @patch("bailian.request", side_effect=TimeoutError)
    def test_uncertain_submission(self, api):
        with self.assertRaises(TimeoutError):
            bailian.run("test", True)
        self.assertEqual(bailian.run("test", True), "UNCONFIRMED")
        api.assert_called_once()

    @patch("bailian.request")
    def test_failed(self, api):
        api.side_effect = [{"task_id":"abc"}, {"task_status":"FAILED"}]
        self.assertEqual(bailian.run("test", True), "FAILED")
        self.assertEqual(bailian.run("test", True), "FAILED")
        self.assertEqual(api.call_count, 2)
