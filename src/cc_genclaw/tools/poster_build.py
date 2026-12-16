"""Validate and render an editable fixed-canvas poster project."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from ..runtime.artifacts import record_artifact
from ..runtime.session_dir import get_session_dir
from .base import BaseTool

REPO_ROOT = Path(__file__).resolve().parents[3]
VENDOR_ROOT = REPO_ROOT / "vendor" / "editable-design"
SCRIPT_DIR = VENDOR_ROOT / "scripts"
PDF_EXPORT = REPO_ROOT / "scripts" / "export-poster-pdf.mjs"


def _run(command: List[str], cwd: Path, timeout: int = 120):
    return subprocess.run(command, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)


class PosterBuildTool(BaseTool):
    name = "poster_build"
    description = "Validate, render the PNG and PDF, and package the editable HTML poster, then attempt to create its editor and exploded layer view."
    parameters_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "project_dir": {"type": "string"},
            "html": {"type": "string", "description": "Complete self-contained editable poster HTML."},
        },
        "required": ["project_dir", "html"],
        "additionalProperties": False,
    }

    def execute(self, args: Dict[str, Any], signal: Any = None):
        session_root = Path(get_session_dir()).resolve()
        project = Path(str(args.get("project_dir") or "")).expanduser().resolve()
        html = str(args.get("html") or "")
        if not project.is_dir() or not project.is_relative_to(session_root):
            return self.err("project_dir must be an existing project inside the current session directory.")
        if not html.strip():
            return self.err("html must contain the complete poster document.")
        if len(html.encode("utf-8")) > 2_000_000:
            return self.err("Poster HTML exceeds the 2 MB tool limit.")
        index_html = project / "index.html"
        poster_json = project / "poster.json"
        if not poster_json.is_file():
            return self.err("poster.json is missing from this project.")
        try:
            canvas = json.loads(poster_json.read_text(encoding="utf-8"))["canvas"]
            width, height = int(canvas["width"]), int(canvas["height"])
        except Exception as exc:
            return self.err(f"poster.json has an invalid canvas specification: {exc}")
        if f'data-canvas-width="{width}"' not in html or f'data-canvas-height="{height}"' not in html:
            return self.err(f"HTML artboard must declare data-canvas-width=\"{width}\" and data-canvas-height=\"{height}\".")
        index_html.write_text(html, encoding="utf-8")

        checker = SCRIPT_DIR / "check-poster.sh"
        renderer = SCRIPT_DIR / "render-poster.sh"
        if not checker.is_file() or not renderer.is_file():
            return self.err("Vendored Editable-Design poster validation or renderer scripts are missing.")
        try:
            check = _run(["bash", str(checker), str(index_html)], project, timeout=30)
        except Exception as exc:
            return self.err(f"Poster contract check could not run: {type(exc).__name__}: {exc}")
        if check.returncode != 0:
            return self.err(json.dumps({
                "status": "contract_failed",
                "stdout": check.stdout[-4000:],
                "stderr": check.stderr[-4000:],
                "index_html_path": str(index_html),
            }, ensure_ascii=False))

        output_dir = project / "out"
        output_dir.mkdir(parents=True, exist_ok=True)
        png_path = output_dir / "poster.png"
        try:
            render = _run(["bash", str(renderer), str(index_html), str(png_path)], project, timeout=150)
        except Exception as exc:
            return self.err(f"Poster renderer could not run: {type(exc).__name__}: {exc}")
        if render.returncode != 0 or not png_path.is_file():
            return self.err(json.dumps({
                "status": "render_failed",
                "stdout": render.stdout[-4000:],
                "stderr": render.stderr[-4000:],
                "index_html_path": str(index_html),
            }, ensure_ascii=False))

        warnings = []
        node = shutil.which("node")
        node_modules = SCRIPT_DIR / "node_modules" / "puppeteer-core"
        pdf_path = output_dir / "poster.pdf"
        pdf_status = "not_attempted"
        wire_status = "not_attempted"
        verify_status = "not_attempted"
        layers_status = "not_attempted"
        if not node:
            warnings.append("Node.js is unavailable; PDF, editor, layer view and browser verification were not built.")
        elif not node_modules.exists():
            warnings.append("Editable-Design Node dependencies are not installed. Run npm ci --prefix vendor/editable-design/scripts to enable PDF, editor and visual verification.")
        else:
            try:
                if PDF_EXPORT.is_file():
                    pdf = _run([node, str(PDF_EXPORT), str(index_html), str(pdf_path)], project, timeout=150)
                    pdf_status = "built" if pdf.returncode == 0 and pdf_path.is_file() else "failed"
                    if pdf_status == "failed":
                        warnings.append("PDF export failed: " + (pdf.stderr or pdf.stdout)[-1500:])
                else:
                    warnings.append("The first-party PDF export script is missing.")

                wired = _run([node, str(SCRIPT_DIR / "wire-editor.mjs"), str(index_html)], project, timeout=90)
                if wired.returncode != 0:
                    wire_status = "failed"
                    warnings.append("Editor wiring failed: " + (wired.stderr or wired.stdout)[-1500:])
                else:
                    wire_status = "built"
                    verify = _run([node, str(SCRIPT_DIR / "verify.mjs"), str(index_html)], project, timeout=150)
                    verify_status = "passed" if verify.returncode == 0 else "failed"
                    if verify.returncode != 0:
                        warnings.append("Browser verification reported issues: " + (verify.stderr or verify.stdout)[-1500:])
                    exploded = _run([node, str(SCRIPT_DIR / "explode.mjs"), str(index_html)], project, timeout=150)
                    layers_status = "built" if exploded.returncode == 0 else "failed"
                    if exploded.returncode != 0:
                        warnings.append("Layer breakdown failed: " + (exploded.stderr or exploded.stdout)[-1500:])
            except Exception as exc:
                warnings.append(f"Browser export or editor verification could not complete: {type(exc).__name__}: {exc}")

        report = {
            "status": "success",
            "canvas": {"width": width, "height": height},
            "index_html_path": str(index_html),
            "png_path": str(png_path),
            "pdf_path": str(pdf_path) if pdf_path.is_file() else None,
            "editor_html_path": str(project / "editor.html") if (project / "editor.html").is_file() else None,
            "layers_html_path": str(project / "layers.html") if (project / "layers.html").is_file() else None,
            "pdf_status": pdf_status,
            "editor_status": wire_status,
            "browser_verification": verify_status,
            "layers_status": layers_status,
            "contract_check": check.stdout.strip(),
            "render_output": render.stdout.strip(),
            "warnings": warnings,
            "visual_review_required": True,
        }
        (project / "build-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            record_artifact(str(png_path), tool_name="poster_build", role="final", kind="image", label="Rendered poster", out_dir=str(project))
            if pdf_path.is_file():
                record_artifact(str(pdf_path), tool_name="poster_build", role="final_pdf", kind="file", label="Poster PDF", out_dir=str(project))
            record_artifact(str(index_html), tool_name="poster_build", role="source", kind="html", label="Editable poster HTML", out_dir=str(project))
        except Exception:
            pass
        return self.ok(json.dumps(report, ensure_ascii=False))
