"""Load the main system prompt, project skills and curated design research."""

from __future__ import annotations

import os
import platform
import time
from pathlib import Path
from typing import Optional

_DEFAULT_PATH = Path(__file__).parent / "system.md"
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_SKILLS_ROOT = _PROJECT_ROOT / "skills"
_RESEARCH_PATH = _PROJECT_ROOT / "knowledge" / "layout-research" / "README.md"


def _load_project_skills() -> str:
    """Load first-party project skills in deterministic order.

    Only skills under the repository's top-level skills directory are loaded.
    Vendored upstream skills remain reference material and are not injected
    wholesale into the agent context.
    """
    if not _SKILLS_ROOT.is_dir():
        return ""
    sections = []
    for path in sorted(_SKILLS_ROOT.glob("*/SKILL.md")):
        try:
            content = path.read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if content:
            sections.append(f"## Skill: {path.parent.name}\n\n{content}")
    return "\n\n".join(sections)


def _load_project_knowledge() -> str:
    """Load the curated layout research notes, if present."""
    try:
        content = _RESEARCH_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    return content


def render_system_prompt(
    cwd: Optional[str] = None,
    model: str = "unknown",
    template_path: Optional[Path] = None,
    include_skills: bool = True,
) -> str:
    """Render the system prompt and optionally append project skills and knowledge."""
    path = Path(template_path) if template_path else _DEFAULT_PATH
    text = path.read_text(encoding="utf-8")

    substitutions = {
        "cwd": cwd or os.getcwd(),
        "platform": platform.system(),
        "shell": os.environ.get("SHELL", "unknown"),
        "os_version": platform.platform(),
        "session_date": time.strftime("%Y-%m-%d"),
        "model": model,
    }
    for key, value in substitutions.items():
        text = text.replace("{{" + key + "}}", str(value))

    if include_skills:
        skills = _load_project_skills()
        if skills:
            text += "\n\n# Loaded project skills\n\n" + skills
        knowledge = _load_project_knowledge()
        if knowledge:
            text += "\n\n# Curated design research\n\n" + knowledge
    return text


def render_system_prompt_with_tools(
    tool_card_dir: Path,
    cwd: Optional[str] = None,
    model: str = "unknown",
    template_path: Optional[Path] = None,
) -> str:
    """Render the system prompt, project skills, curated knowledge and tool index."""
    base = render_system_prompt(cwd=cwd, model=model, template_path=template_path)
    from .capability_loader import render_tools_listing

    listing = render_tools_listing(tool_card_dir)
    return base + "\n\n## Available tools (full schemas in tools parameter)\n\n" + listing
