# Development

## Current baseline

The agent runtime and core generation tools are imported from GenClaw. The editable poster starter, editor, replay components, validation scripts and reference material are vendored from Editable-Design under its Apache-2.0 licence.

The inherited Python package remains under `src/cc_genclaw` temporarily to avoid a risky mechanical rename before the runtime has been fully mapped.

## Python setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp config.example.yaml config.yaml
```

Configure an OpenAI-compatible reasoning endpoint in the local `config.yaml`. NVIDIA NIM is supported when the selected model is enabled for the account. Keep real credentials out of Git.

## Poster tooling setup

Editable-Design's browser utilities require Node.js 22.12 or newer, npm dependencies and a Chromium-based browser.

```bash
node --version
npm ci --prefix vendor/editable-design/scripts
```

Install Chrome/Chromium or configure `EDITABLE_DESIGN_BROWSER` to point to a Chromium executable. The PNG renderer uses a headless browser. The PDF exporter uses Puppeteer Core to create a single-page PDF with live vector text and geometry. The editor wiring, visual verification and layer breakdown additionally require the vendored Puppeteer Core dependency.

## Brand asset directory

Set `MAGIC_MAKE_BRAND_SOURCE_DIR` in `config.yaml` to the approved brand asset directory. The directory is read-only. Generated projects, copied assets, manifests, previews and run traces are stored separately under `MAGIC_MAKE_RUNS_DIR`.

Do not copy confidential brand assets into the Git repository.

## Run the inherited UI

```bash
chainlit run src/cc_genclaw/ui/chainlit_app.py -w
```

The UI is still the inherited Chainlit shell. The poster tools are registered in the GenClaw runtime and are available to the agent.

## Tests

```bash
python -m unittest discover -s tests -v
```

The unit tests cover project creation, read-only asset search, asset import provenance and session-path restrictions. Browser rendering and PDF export require a local Chromium installation and should be tested separately.

## Development rules

- Keep changes small and testable.
- Preserve upstream attribution and licence notices.
- Never commit credentials, private assets, customer content or generated client deliverables.
- Keep configured brand directories read-only.
- Add renderers and providers behind interfaces.
- Record source and licence for vendored code and design resources.
