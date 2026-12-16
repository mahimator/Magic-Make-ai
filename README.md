# Magic Make AI

An autonomous graphic-design agent built on the GenClaw agent harness.

**Status:** foundation in progress. The initial implementation is derived from [GenClaw](https://github.com/yejy53/GenClaw), with upstream attribution and licence notices retained. This repository is not currently a GitHub-native fork.

## Project direction

Magic Make AI turns a natural-language creative brief into a researched, editable, quality-checked visual deliverable. The agent acts as a creative director and orchestrator; specialised tools perform research, asset discovery, composition, rendering, inspection and export.

The first milestone is a reliable corporate poster workflow. The architecture is intended to expand to presentations, brochures, infographics and social graphics without replacing the underlying production engine.

## Principles

- Brand source files are read-only and remain outside generated project data.
- Explicit brand rules outrank inferred patterns and general design research.
- Never invent company facts, brand assets, logos, dates, claims or approved imagery.
- Prefer editable, structured design documents over flattened-only outputs.
- Render and inspect every deliverable before calling it complete.
- Preserve stable object identities so revisions can target individual elements.
- Keep model providers, renderers and UI replaceable behind clear interfaces.
- Never commit API keys, credentials, confidential brand files or generated client assets.

## Upstream foundation

The initial agent foundation is based on GenClaw by Junyan Ye and contributors:
https://github.com/yejy53/GenClaw

GenClaw's MIT licence is retained in `LICENSE`. See `docs/UPSTREAM.md` for provenance and integration notes.

## Planned architecture

- **Agent runtime:** planning, tool orchestration, sessions, event stream and traceable runs.
- **Design intelligence:** brand knowledge, layout research, art direction and design skills.
- **Production engine:** editable scene graph, SVG, HTML/CSS, typography and image processing.
- **Asset intelligence:** search and retrieval from approved, user-configured asset directories.
- **Visual QA:** rendered preview inspection, brand checks, text checks and targeted repair.
- **Delivery:** PDF, PNG, SVG and editable source bundles.

## Development

See [docs/ROADMAP.md](docs/ROADMAP.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

No production model endpoint or API key is configured by default. Copy `.env.example` and configure a compatible provider only when ready to run the agent.
