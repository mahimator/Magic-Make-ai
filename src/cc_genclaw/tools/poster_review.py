"""Visual design critique for editable corporate poster renders."""

from __future__ import annotations

import base64
import json
import mimetypes
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List

from ..llm import LLMClient, LLMConfig
from ..runtime.artifacts import record_artifact
from ..runtime.session_dir import get_session_dir, tool_output_dir
from .base import BaseTool


_REVIEW_SYSTEM = """You are the senior art director and production QA reviewer for Magic Make AI.
Review the attached rendered corporate poster as a professional design deliverable, not as an image-generation prompt.

Assess:
- hierarchy: what is noticed first, second and third, and whether it matches the brief
- composition, balance, alignment, spacing, rhythm and use of negative space
- typography: type scale, line length, line breaks, consistency and legibility
- contrast, colour relationships and accessibility at the intended viewing size
- image/logo quality, crop, resolution, placement and visual integration
- brand compliance ONLY against supplied explicit rules and approved-asset evidence
- exact copy presence and legibility using the supplied HTML text inventory; do not invent missing copy
- clipping, collisions, awkward wrapping, inconsistent margins and unfinished details
- whether the result looks intentional, polished and suitable for its stated corporate context

Evidence discipline:
- Separate explicit brand rules from observed asset patterns and uncertain inference.
- Never infer a brand colour, font, logo variant or rule that was not supplied.
- If brand evidence is absent, say compliance is unverified rather than inventing a violation.
- Do not penalize a deliberate stylistic choice merely because it is unconventional. Explain the actual communication or usability problem.
- Exact wording is validated against the supplied source text inventory, not OCR guesses from the raster.
- Be specific and actionable. Name the affected region and layer ID when the inventory provides one.
- Do not ask for broad redesign if a local correction will solve the problem.
- A poster is not ready merely because it is technically valid HTML or rendered successfully.

Return ONLY valid JSON matching this schema:
{
  "verdict": "PASS" | "NEEDS_REVISION",
  "summary": "one concise art-direction assessment",
  "issues": [
    {
      "category": "hierarchy" | "composition" | "typography" | "spacing" | "contrast" | "brand" | "imagery" | "copy" | "clipping" | "craft",
      "severity": "minor" | "major" | "critical",
      "location": "specific region or element",
      "layer_id": "known data-layer-id or empty string",
      "evidence": "what is visibly wrong and why it matters",
      "fix_instruction": "one concrete change to make"
    }
  ],
  "preserve": ["successful choices that must remain unchanged"],
  "brand_evidence_status": "verified" | "partial" | "unavailable",
  "next_action": "revise" | "approve"
}
PASS requires no unresolved major or critical issue. Use NEEDS_REVISION when material improvements are required. Return at most 8 issues, sorted by severity and impact. Do not return generic advice."""


class _VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: List[str] = []
        self.layers: List[str] = []
        self._hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        layer = attrs_dict.get("data-layer-id")
        if layer:
            self.layers.append(layer)
        if tag in {"script", "style", "noscript"}:
            self._hidden_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript"} and self._hidden_depth:
            self._hidden_depth -= 1

    def handle_data(self, data):
        if not self._hidden_depth and data.strip():
            self.parts.append(" ".join(data.split()))


def _json_object(raw: str) -> Dict[str, Any]:
    value = raw.strip()
    value = re.sub(r"^\`\`\`(?:json)?\\s*", "", value)
    value = re.sub(r"\\s*\`\`\`$", "", value)
    match = re.search(r"\\{[\\s\\S]*\\}", value)
    if not match:
        raise ValueError("The review model did not return a JSON object.")
    obj = json.loads(match.group(0))
    if not isinstance(obj, dict):
        raise ValueError("The review response must be a JSON object.")
    return obj


def _within(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


class PosterReviewTool(BaseTool):
    name = "poster_review"
    description = "Inspect a rendered corporate poster and return specific art-direction, brand-evidence and production corrections."
    parameters_schema: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "image_path": {"type": "string", "description": "Absolute path to the rendered poster PNG."},
            "original_brief": {"type": "string", "description": "Original user brief and requirements."},
            "brand_rules_summary": {"type": "string", "description": "Explicit brand rules with their source, or empty if none were supplied."},
            "layout_intent": {"type": "string", "description": "Intended hierarchy, layout and communication goal."},
            "required_copy": {"type": "array", "items": {"type": "string"}, "description": "Verbatim required copy strings."},
            "max_issues": {"type": "integer", "description": "Maximum issues to return, default 8."}
        },
        "required": ["image_path", "original_brief"],
        "additionalProperties": False
    }

    def execute(self, args: Dict[str, Any], signal: Any = None):
        session = Path(get_session_dir()).resolve()
        image_path = Path(str(args.get("image_path") or "")).expanduser()
        if not image_path.is_absolute() or not image_path.is_file():
            return self.err("image_path must be an existing absolute file path.")
        image_path = image_path.resolve()
        if not _within(image_path, session):
            return self.err("The review image must be inside the current session directory.")
        if image_path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            return self.err("poster_review accepts PNG, JPEG or WebP renders.")
        if image_path.stat().st_size > 15 * 1024 * 1024:
            return self.err("The review image exceeds the 15 MB limit.")

        brief = str(args.get("original_brief") or "").strip()
        if not brief:
            return self.err("original_brief is required.")
        rules = str(args.get("brand_rules_summary") or "").strip() or "No explicit brand rules were supplied. Do not infer them."
        layout = str(args.get("layout_intent") or "").strip() or "(not separately specified)"
        required_copy = args.get("required_copy") or []
        if not isinstance(required_copy, list):
            return self.err("required_copy must be a list of strings.")
        required_copy = [str(item) for item in required_copy if str(item).strip()]

        # The standard project layout is project/out/poster.png.
        project = image_path.parent.parent
        html_path = project / "index.html"
        html_inventory = "(HTML source not found beside the render.)"
        layer_ids: List[str] = []
        if html_path.is_file() and _within(html_path, session):
            try:
                parser = _VisibleText()
                parser.feed(html_path.read_text(encoding="utf-8")[:500_000])
                html_inventory = "\\n".join(parser.parts)[:12_000] or "(no visible text extracted)"
                layer_ids = parser.layers[:250]
            except Exception as exc:
                html_inventory = f"(HTML text extraction failed: {type(exc).__name__})"

        mime = mimetypes.guess_type(str(image_path))[0] or "image/png"
        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        model = os.getenv("POSTER_REVIEW_MODEL") or os.getenv("MAIN_LLM_MODEL_NAME") or os.getenv("OPENAI_MODEL_NAME") or "gpt-4o"
        user_text = (
            f"ORIGINAL BRIEF:\\n{brief[:12000]}\\n\\n"
            f"EXPLICIT BRAND RULES AND EVIDENCE:\\n{rules[:8000]}\\n\\n"
            f"LAYOUT INTENT:\\n{layout[:5000]}\\n\\n"
            f"REQUIRED COPY (verbatim):\\n{json.dumps(required_copy, ensure_ascii=False)}\\n\\n"
            f"VISIBLE TEXT EXTRACTED FROM THE EDITABLE HTML:\\n{html_inventory}\\n\\n"
            f"KNOWN EDITABLE LAYER IDS:\\n{json.dumps(layer_ids, ensure_ascii=False)}\\n\\n"
            f"Return no more than {max(1, min(int(args.get('max_issues') or 8), 8))} high-impact issues."
        )
        try:
            config = LLMConfig.from_env()
            config.model = model
            client = LLMClient(config)
            response = client.create(
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}"}}
                    ]
                }],
                system=_REVIEW_SYSTEM,
            )
            raw = response["choices"][0]["message"].get("content") or ""
            result = _json_object(raw)
            verdict = str(result.get("verdict") or "").upper()
            if verdict not in {"PASS", "NEEDS_REVISION"}:
                raise ValueError("Review model returned an invalid verdict.")
            issues = result.get("issues") if isinstance(result.get("issues"), list) else []
            normalized = []
            for issue in issues[:8]:
                if not isinstance(issue, dict):
                    continue
                normalized.append({
                    "category": str(issue.get("category") or "craft"),
                    "severity": str(issue.get("severity") or "major"),
                    "location": str(issue.get("location") or "unspecified"),
                    "layer_id": str(issue.get("layer_id") or ""),
                    "evidence": str(issue.get("evidence") or ""),
                    "fix_instruction": str(issue.get("fix_instruction") or ""),
                })
            if verdict == "PASS" and any(i["severity"] in {"major", "critical"} for i in normalized):
                verdict = "NEEDS_REVISION"
            payload = {
                "status": "success",
                "verdict": verdict,
                "summary": str(result.get("summary") or "").strip(),
                "issues": normalized,
                "preserve": [str(x) for x in result.get("preserve", []) if str(x).strip()][:12] if isinstance(result.get("preserve"), list) else [],
                "brand_evidence_status": str(result.get("brand_evidence_status") or "unavailable"),
                "next_action": "approve" if verdict == "PASS" else "revise",
                "image_path": str(image_path),
                "model": model,
                "html_text_inventory_available": html_path.is_file(),
            }
        except Exception as exc:
            return self.err(json.dumps({"status": "failed", "error": f"poster_review failed: {type(exc).__name__}: {exc}"}, ensure_ascii=False))

        try:
            out_dir = Path(tool_output_dir("poster_review"))
            report_path = out_dir / "review.json"
            report_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
            record_artifact(report_path, tool_name="poster_review", role="design_review", kind="json", label="Poster design review", out_dir=str(out_dir))
        except Exception:
            pass
        return self.ok(json.dumps(payload, ensure_ascii=False))
