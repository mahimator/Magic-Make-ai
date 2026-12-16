# Development

## Current baseline

The initial source baseline is imported from GenClaw. Its Python package remains under `src/cc_genclaw` temporarily to minimise risky mechanical changes during the initial import. This is intentional and will be reconsidered after the runtime and import graph are mapped.

## Setup

The inherited project uses Python and Chainlit:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
playwright install chromium
cp config.genclaw.example.yaml config.yaml
```

The inherited configuration is a reference only. Do not add real API keys to tracked files. Model and image-generation settings will be reviewed before enabling any paid provider.

## Run inherited UI

```bash
chainlit run src/cc_genclaw/ui/chainlit_app.py -w
```

This launches the inherited GenClaw prototype, not yet the finished Magic Make AI product.

## Rules

- Keep changes small and testable.
- Preserve upstream attribution and licence notices.
- Never commit credentials, private assets, customer content or generated client deliverables.
- Keep configured brand directories read-only.
- Add renderers and providers behind interfaces.
- Record source and licence for vendored code and design resources.
