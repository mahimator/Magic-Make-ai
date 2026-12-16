"""Copy an approved brand asset into a generated poster project, preserving source."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any, Dict

from ..runtime.session_dir import get_session_dir
from .base import BaseTool

_IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".svg"}


class PosterImportAssetTool(BaseTool):
    name = "poster_import_asset"
    description = "Copy one selected asset from the configured read-only brand directory into the current generated poster project and record provenance."
    parameters_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "project_dir": {"type": "string"},
            "source_path": {"type": "string"},
        },
        "required": ["project_dir", "source_path"],
        "additionalProperties": False,
    }

    def execute(self, args: Dict[str, Any], signal: Any = None):
        configured = os.environ.get("MAGIC_MAKE_BRAND_SOURCE_DIR", "").strip()
        if not configured:
            return self.err("No brand asset directory is configured.")
        brand_root = Path(configured).expanduser().resolve()
        session_root = Path(get_session_dir()).resolve()
        project = Path(str(args.get("project_dir") or "")).expanduser().resolve()
        source = Path(str(args.get("source_path") or "")).expanduser().resolve()
        if not project.is_dir() or not project.is_relative_to(session_root):
            return self.err("project_dir must be an existing project inside the current session directory.")
        if not source.is_file() or source.is_symlink() or not source.is_relative_to(brand_root):
            return self.err("source_path must be a regular file inside the configured brand source directory.")
        if source.suffix.lower() not in _IMAGE_TYPES:
            return self.err(f"Only raster images and SVG assets can be imported into posters, not {source.suffix or 'unknown files'}.")
        assets_dir = project / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        destination = assets_dir / source.name
        if destination.exists():
            stem, suffix = source.stem, source.suffix
            index = 2
            while destination.exists():
                destination = assets_dir / f"{stem}-{index}{suffix}"
                index += 1
        shutil.copy2(source, destination)
        digest = hashlib.sha256(destination.read_bytes()).hexdigest()
        manifest_path = project / "asset-manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"assets": []}
        except (OSError, json.JSONDecodeError):
            manifest = {"assets": []}
        relative_source = source.relative_to(brand_root).as_posix()
        item = {
            "source_relative_path": relative_source,
            "project_relative_path": destination.relative_to(project).as_posix(),
            "filename": source.name,
            "sha256": digest,
            "source_modified_time": source.stat().st_mtime,
        }
        manifest.setdefault("assets", []).append(item)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return self.ok(json.dumps({
            "status": "success",
            "project_asset_path": str(destination.relative_to(project).as_posix()),
            "absolute_project_asset_path": str(destination),
            "source_relative_path": relative_source,
            "sha256": digest,
            "source_modified": False,
        }, ensure_ascii=False))
