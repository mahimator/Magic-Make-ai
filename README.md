# Magic Make AI

An autonomous graphic-design agent built on the GenClaw agent harness and the Editable-Design production toolkit.

**Status:** active foundation and first poster workflow integration.

## What this is

Magic Make AI turns a creative brief into an editable, rendered and quality-checked visual deliverable. The model acts as creative director and orchestrator; specialised tools handle brand asset discovery, composition, rendering, inspection and export.

The first milestone is a reliable corporate poster workflow. The architecture is intended to expand to social graphics, infographics, brochures and presentations.

## Current foundation

- GenClaw agent runtime, perception, planning, sessions, tool discovery and image/text design tools.
- Editable-Design's fixed-canvas poster starter, HTML layer editor, replay components, validation and rendering scripts.
- Project-local skills for poster design, brand intelligence and layout research.
- Read-only corporate asset search and import tools with provenance tracking.
- Poster project creation, fixed-canvas contract checks, PNG rendering and Chromium-based PDF export.

## Principles

- Brand source files are read-only.
- Explicit approved brand rules outrank observed patterns and general design research.
- Never invent facts, dates, prices, logos, slogans, brand rules or approved assets.
- Prefer editable, structured design documents over flattened-only images.
- Render and inspect every deliverable before calling it complete.
- Keep model providers and renderers replaceable.
- Never commit API keys, confidential brand files or generated client deliverables.

## Upstream provenance

- [GenClaw](https://github.com/yejy53/GenClaw), MIT. Its licence is retained at the repository root and provenance is documented in [docs/UPSTREAM.md](docs/UPSTREAM.md).
- [Editable-Design](https://github.com/yejy53/Editable-Design), Apache-2.0. The relevant skill, editor, poster starter, references and scripts are vendored under [vendor/editable-design](vendor/editable-design), with its licence and notices retained.

This repository was populated by importing source files. It is not a GitHub-native fork of GenClaw.

## Development

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md), and [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

The inherited UI uses Python and Chainlit. Editable-Design's browser tools require Node.js 22.12+ and a Chromium-based browser. Install the browser automation dependency with:

```bash
npm ci --prefix vendor/editable-design/scripts
```

Copy `config.example.yaml` to `config.yaml` and configure an approved OpenAI-compatible reasoning endpoint. NVIDIA NIM can be used when the selected model is enabled on the account. Image generation remains disabled by default.

No production model endpoint, API key or corporate asset directory is configured by default.
