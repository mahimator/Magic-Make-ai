"""Load model and project settings from config.yaml into the environment."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

DEFAULT_CONFIG_PATH = str(Path(__file__).resolve().parents[2] / "config.yaml")

_FORCE_OVERRIDE_KEYS = {
    "TAVILY_API_KEY", "TAVILY_BASE_URL",
    "MAIN_LLM_ACTIVE_PROFILE", "MAIN_LLM_API_KEY", "MAIN_LLM_BASE_URL",
    "MAIN_LLM_MODEL_NAME", "CODE_LLM_ENABLED", "CODE_LLM_BASE_URL",
    "CODE_LLM_API_KEY", "CODE_LLM_MODEL_NAME", "SVG_GEN_MODEL_NAME",
    "SVG_REVIEW_MODEL_NAME", "SCENE_DRAFT_GEN_MODEL",
    "SCENE_DRAFT_REVIEW_MODEL", "OPENAI_API_KEY", "OPENAI_BASE_URL",
    "OPENAI_MODEL_NAME", "MAGIC_MAKE_BRAND_SOURCE_DIR", "MAGIC_MAKE_RUNS_DIR",
}

_MAIN_LLM_PROFILE_KEYS = {
    "base_url": "MAIN_LLM_BASE_URL",
    "api_key": "MAIN_LLM_API_KEY",
    "model": "MAIN_LLM_MODEL_NAME",
    "model_name": "MAIN_LLM_MODEL_NAME",
}


def _apply_main_llm_profile(cfg: Dict[str, Any]) -> None:
    active = (os.environ.get("MAIN_LLM_ACTIVE_PROFILE")
              or str(cfg.get("MAIN_LLM_ACTIVE_PROFILE") or "")).strip()
    if not active:
        return
    profiles = cfg.get("MAIN_LLM_PROFILES")
    if not isinstance(profiles, dict):
        raise ValueError("MAIN_LLM_ACTIVE_PROFILE is set but MAIN_LLM_PROFILES is missing or invalid.")
    profile = profiles.get(active)
    if not isinstance(profile, dict):
        available = ", ".join(sorted(str(k) for k in profiles.keys())) or "(none)"
        raise ValueError(f"MAIN_LLM_ACTIVE_PROFILE={active!r} not found. Available: {available}.")
    cfg["MAIN_LLM_ACTIVE_PROFILE"] = active
    for raw_key, value in profile.items():
        env_key = _MAIN_LLM_PROFILE_KEYS.get(str(raw_key).strip().lower())
        if env_key and value is not None:
            cfg[env_key] = str(value)


def load_genclaw_config(yaml_path: Optional[str] = None) -> Dict[str, Any]:
    """Load local configuration; existing process environment wins over YAML."""
    path = (
        yaml_path
        or os.environ.get("MAGIC_MAKE_CONFIG_PATH")
        or os.environ.get("GENCLAW_CONFIG_PATH")
        or DEFAULT_CONFIG_PATH
    )
    config_path = Path(path).expanduser()
    if not config_path.is_file():
        raise FileNotFoundError(
            f"Magic Make config.yaml not found at {config_path}. "
            "Copy config.example.yaml to config.yaml and configure the model endpoint."
        )

    with config_path.open("r", encoding="utf-8") as handle:
        cfg: Dict[str, Any] = yaml.safe_load(handle) or {}
    _apply_main_llm_profile(cfg)

    user_env = {key: os.environ[key] for key in _FORCE_OVERRIDE_KEYS if key in os.environ}
    proxy_keys = {"HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"}
    proxy_on = bool(cfg.get("proxy_on", False))
    for key, value in cfg.items():
        if isinstance(key, str) and key.isupper() and isinstance(value, str):
            if key in proxy_keys and not proxy_on:
                continue
            os.environ.setdefault(key, value)

    for key, value in user_env.items():
        os.environ[key] = value
        cfg[key] = value

    main_base = os.environ.get("OPENAI_BASE_URL") or os.environ.get("MAIN_LLM_BASE_URL")
    main_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("MAIN_LLM_API_KEY")
    if main_base and not os.environ.get("GEMINI_BASE_URL"):
        os.environ["GEMINI_BASE_URL"] = main_base
        cfg["GEMINI_BASE_URL"] = main_base
    if main_key and not os.environ.get("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = main_key
        cfg["GEMINI_API_KEY"] = main_key

    return cfg


def get_session_root(cfg: Optional[Dict[str, Any]] = None) -> str:
    """Return the root for generated runs, preferring Magic Make settings."""
    env = os.environ.get("MAGIC_MAKE_RUNS_DIR") or os.environ.get("CC_GENCLAW_RUNS_DIR")
    if env:
        return str(Path(env).expanduser())
    return str(Path(__file__).resolve().parents[2] / "runs")
