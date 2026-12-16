"""Create isolated fixed-canvas poster projects from the vendored starter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from ..runtime.session_dir import tool_output_dir
from .base import BaseTool

REPO_ROOT = Path(__file__).resolve().parents[3]
STARTER = REPO_ROOT / "vendor" / "editable-design" / "assets" / "poster-starter"


class PosterProjectTool(BaseTool):
    name = "poster_project"
    description = "Create a new isolated editable poster project with a fixed artboard and project manifest."
    parameters_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "brief": {"type": "string", "description": "The original design brief."},
            "title": {"type": "string", "description": "Short internal project title."},
            "width": {"type": "integer", "default": 1200},
            "height": {"type": "integer", "default": 1600},
        },
        "required": ["brief"],
        "additionalProperties": False,
    }

    def execute(self, args: Dict[str, Any], signal: Any = None):
        brief = str(args.get("brief") or "").strip()
        if not brief:
            return self.err("poster_project requires a non-empty brief")
        try:
            width = int(args.get("width") or 1200)
            height = int(args.get("height") or 1600)
        except (TypeError, ValueError):
            return self.err("width and height must be integers")
        if not (320 <= width <= 10000 and 320 <= height <= 10000):
            return self.err("Canvas dimensions must be between 320 and 10000 pixels.")
        if width * height > 40_000_000:
            return self.err("Canvas exceeds the 40-megapixel safety limit.")

        starter_html = STARTER / "index.html"
        if not starter_html.is_file():
            return self.err(f"Vendored poster starter is missing: {starter_html}")
        root = Path(tool_output_dir("poster_project")).resolve()
        project = root / "project"
        (project / "assets").mkdir(parents=True, exist_ok=True)
        (project / "reference").mkdir(parents=True, exist_ok=True)
        (project / "out").mkdir(parents=True, exist_ok=True)

        html = starter_html.read_text(encoding="utf-8")
        html = html.replace("width: 1200px;", f"width: {width}px;")
        html = html.replace("height: 1600px;", f"height: {height}px;")
        html = html.replace('data-canvas-width="1200"', f'data-canvas-width="{width}"')
        html = html.replace('data-canvas-height="1600"', f'data-canvas-height="{height}"')
        (project / "index.html").write_text(html, encoding="utf-8")

        poster_config = {
            "canvas": {"width": width, "height": height},
            "scale": 2,
            "dpi": None,
            "zones": None,
        }
        (project / "poster.json").write_text(
            json.dumps(poster_config, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        (project / "brief.md").write_text(brief + "\n", encoding="utf-8")
        manifest = {
            "schema_version": 1,
            "title": str(args.get("title") or "Untitled poster"),
            "status": "initialized",
            "canvas": poster_config["canvas"],
            "assets": [],
        }
        (project / "project.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        payload = {
            "status": "success",
            "project_dir": str(project),
            "index_html_path": str(project / "index.html"),
            "poster_json_path": str(project / "poster.json"),
            "assets_dir": str(project / "assets"),
            "canvas": poster_config["canvas"],
            "next_step": "Search approved brand assets, import any selected assets, then replace the starter HTML with the complete editable composition.",
        }
        return self.ok(json.dumps(payload, ensure_ascii=False))
