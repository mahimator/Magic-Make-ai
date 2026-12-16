"""Unit tests for the first Magic Make poster tools."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cc_genclaw.tools.brand_asset_search import BrandAssetSearchTool
from cc_genclaw.tools.poster_import_asset import PosterImportAssetTool
from cc_genclaw.tools.poster_project import PosterProjectTool
from cc_genclaw.tools.poster_build import PosterBuildTool


class PosterToolTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_poster_project_creates_fixed_canvas_project(self):
        turn_dir = self.root / "turn"
        with patch("cc_genclaw.tools.poster_project.tool_output_dir", return_value=str(turn_dir)):
            result = PosterProjectTool().execute({
                "brief": "A corporate announcement poster with supplied copy.",
                "title": "Announcement",
                "width": 1080,
                "height": 1350,
            })
        self.assertFalse(result.is_error)
        payload = json.loads(result.content)
        project = Path(payload["project_dir"])
        self.assertTrue((project / "index.html").is_file())
        self.assertTrue((project / "poster.json").is_file())
        self.assertTrue((project / "assets").is_dir())
        config = json.loads((project / "poster.json").read_text(encoding="utf-8"))
        self.assertEqual(config["canvas"], {"width": 1080, "height": 1350})
        html = (project / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-canvas-width="1080"', html)
        self.assertIn('data-canvas-height="1350"', html)

    def test_asset_search_is_read_only(self):
        brand = self.root / "brand"
        logo = brand / "logos" / "company-logo.svg"
        logo.parent.mkdir(parents=True)
        logo.write_text("<svg></svg>", encoding="utf-8")
        before = logo.read_bytes()
        with patch.dict(os.environ, {"MAGIC_MAKE_BRAND_SOURCE_DIR": str(brand)}):
            result = BrandAssetSearchTool().execute({"query": "company logo"})
        self.assertFalse(result.is_error)
        payload = json.loads(result.content)
        self.assertEqual(payload["result_count"], 1)
        self.assertEqual(Path(payload["results"][0]["absolute_path"]), logo.resolve())
        self.assertEqual(logo.read_bytes(), before)

    def test_asset_import_copies_and_records_provenance(self):
        brand = self.root / "brand"
        source = brand / "logos" / "company.svg"
        source.parent.mkdir(parents=True)
        source.write_text("<svg id='brand'></svg>", encoding="utf-8")
        project = self.root / "runs" / "session" / "poster"
        (project / "assets").mkdir(parents=True)
        with patch.dict(os.environ, {"MAGIC_MAKE_BRAND_SOURCE_DIR": str(brand)}), patch(
            "cc_genclaw.tools.poster_import_asset.get_session_dir",
            return_value=str(self.root / "runs" / "session"),
        ):
            result = PosterImportAssetTool().execute({
                "project_dir": str(project),
                "source_path": str(source),
            })
        self.assertFalse(result.is_error)
        payload = json.loads(result.content)
        copied = project / payload["project_asset_path"]
        self.assertTrue(copied.is_file())
        self.assertEqual(copied.read_bytes(), source.read_bytes())
        self.assertEqual(source.read_text(encoding="utf-8"), "<svg id='brand'></svg>")
        manifest = json.loads((project / "asset-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["assets"][0]["source_relative_path"], "logos/company.svg")

    def test_asset_import_rejects_path_outside_brand_root(self):
        brand = self.root / "brand"
        brand.mkdir()
        outside = self.root / "outside.svg"
        outside.write_text("<svg/>", encoding="utf-8")
        project = self.root / "runs" / "session" / "poster"
        project.mkdir(parents=True)
        with patch.dict(os.environ, {"MAGIC_MAKE_BRAND_SOURCE_DIR": str(brand)}), patch(
            "cc_genclaw.tools.poster_import_asset.get_session_dir",
            return_value=str(self.root / "runs" / "session"),
        ):
            result = PosterImportAssetTool().execute({
                "project_dir": str(project),
                "source_path": str(outside),
            })
        self.assertTrue(result.is_error)

    def test_poster_build_rejects_project_outside_session(self):
        session = self.root / "runs" / "session"
        session.mkdir(parents=True)
        outside = self.root / "outside"
        outside.mkdir()
        with patch("cc_genclaw.tools.poster_build.get_session_dir", return_value=str(session)):
            result = PosterBuildTool().execute({
                "project_dir": str(outside),
                "html": "<html></html>",
            })
        self.assertTrue(result.is_error)


if __name__ == "__main__":
    unittest.main()
