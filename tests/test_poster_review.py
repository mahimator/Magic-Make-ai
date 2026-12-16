"""Tests for the poster art-direction review tool."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cc_genclaw.tools.poster_review import PosterReviewTool, _VisibleText, _json_object


class PosterReviewTests(unittest.TestCase):
    def test_parses_plain_and_fenced_json(self):
        expected = {"verdict": "PASS", "issues": []}
        self.assertEqual(_json_object(json.dumps(expected)), expected)
        self.assertEqual(_json_object("json\n" + json.dumps(expected)) if False else _json_object("```json\n" + json.dumps(expected) + "\n```"), expected)

    def test_extracts_visible_copy_and_layer_ids(self):
        parser = _VisibleText()
        parser.feed('<div data-layer-id="headline">Hello world</div><style>.x { color: red }</style><p>Second line</p>')
        self.assertEqual(parser.parts, ["Hello world", "Second line"])
        self.assertEqual(parser.layers, ["headline"])

    def test_rejects_image_outside_session_before_calling_model(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "session"
            root.mkdir()
            outside = Path(temp) / "outside.png"
            outside.write_bytes(b"not a real png")
            with patch("cc_genclaw.tools.poster_review.get_session_dir", return_value=str(root)):
                result = PosterReviewTool().execute({
                    "image_path": str(outside),
                    "original_brief": "A corporate event poster"
                })
            self.assertTrue(result.is_error)
            self.assertIn("inside the current session", result.content)


if __name__ == "__main__":
    unittest.main()
