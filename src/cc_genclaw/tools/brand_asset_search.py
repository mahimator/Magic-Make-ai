"""Read-only filename search over the configured corporate brand asset directory."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List

from .base import BaseTool

_ALLOWED = {
    ".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".svg", ".pdf",
    ".ai", ".eps", ".psd", ".indd", ".otf", ".ttf", ".woff", ".woff2",
    ".docx", ".pptx", ".xlsx", ".txt", ".md",
}


class BrandAssetSearchTool(BaseTool):
    name = "brand_asset_search"
    description = "Search filenames in the configured read-only corporate brand asset directory. Returns candidate paths and metadata without modifying source files."
    parameters_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search terms such as logo, office, campaign, event or product."},
            "limit": {"type": "integer", "default": 15},
        },
        "required": ["query"],
        "additionalProperties": False,
    }

    def execute(self, args: Dict[str, Any], signal: Any = None):
        query = str(args.get("query") or "").strip().lower()
        if not query:
            return self.err("brand_asset_search requires a non-empty query")
        configured = os.environ.get("MAGIC_MAKE_BRAND_SOURCE_DIR", "").strip()
        if not configured:
            return self.err("No brand asset directory is configured. Set MAGIC_MAKE_BRAND_SOURCE_DIR in config.yaml.")
        root = Path(configured).expanduser().resolve()
        if not root.is_dir():
            return self.err(f"Configured brand asset directory does not exist or is not a directory: {root}")
        try:
            limit = max(1, min(30, int(args.get("limit") or 15)))
        except (TypeError, ValueError):
            limit = 15
        tokens = [t for t in re.findall(r"[a-z0-9]+", query) if len(t) > 1]
        matches: List[Dict[str, Any]] = []
        for path in root.rglob("*"):
            try:
                if path.is_symlink() or not path.is_file() or path.suffix.lower() not in _ALLOWED:
                    continue
                resolved = path.resolve()
                if not resolved.is_relative_to(root):
                    continue
                if any(part.startswith(".") for part in path.relative_to(root).parts):
                    continue
                relative = path.relative_to(root).as_posix()
                haystack = relative.lower()
                score = sum(2 if token in path.name.lower() else 1 for token in tokens if token in haystack)
                if score <= 0:
                    continue
                suffix = path.suffix.lower()
                category = "image" if suffix in {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"} else (
                    "vector" if suffix in {".svg", ".ai", ".eps"} else (
                        "font" if suffix in {".otf", ".ttf", ".woff", ".woff2"} else "document"
                    )
                )
                matches.append({
                    "relative_path": relative,
                    "absolute_path": str(resolved),
                    "filename": path.name,
                    "extension": suffix,
                    "category": category,
                    "size_bytes": path.stat().st_size,
                    "score": score,
                })
            except (OSError, ValueError):
                continue
        matches.sort(key=lambda item: (-item["score"], item["relative_path"].lower()))
        payload = {
            "status": "success",
            "source_root": str(root),
            "read_only": True,
            "query": query,
            "result_count": min(limit, len(matches)),
            "results": matches[:limit],
            "note": "Filename search only. A result is a candidate, not proof that the asset is current or approved.",
        }
        return self.ok(json.dumps(payload, ensure_ascii=False))
