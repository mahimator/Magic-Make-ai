# Magic Make AI

**Magic Make AI turns a plain-language brief into an editable HTML/CSS design.** It is a browser-based design workspace hosted on GitHub Pages. A hosted language model builds the design, and FLUX.2 [klein] 4B handles image-to-image asset editing.

## Product architecture

- **Website:** static HTML, CSS, and JavaScript in `site/`, deployed through GitHub Pages.
- **Design engine:** GLM-5.3 (free) through OpenRouter generates complete HTML and CSS from a text prompt. The model is configurable in the Cloudflare Worker.
- **Rendering and editing:** the website renders the generated design in a sandboxed iframe and exposes editable HTML and CSS source. Users can revise the design with another prompt or edit the source directly.
- **Image studio:** FLUX.2 [klein] 4B through Cloudflare Workers AI edits one to four supplied reference images. Image generation is a separate capability and does not control layout or typography.
- **API gateway:** a small Cloudflare Worker keeps provider credentials off the public website, verifies browser requests with Turnstile, and exposes the design and image-editing endpoints.
- **Optional Copilot entry point:** authenticated server-to-server requests can invoke the Worker using a bearer token. Copilot is not the design model.
- **Hosting:** GitHub Pages and Cloudflare Workers. No local Python server, local model, or GPU is required.

## Setup

Follow [the deployment guide](docs/IMAGE_GENERATION_API.md) for Cloudflare Worker deployment, provider secrets, Turnstile, and OpenRouter configuration.

The browser configuration is in `site/assets/config.js`. It contains only the public Worker URL and Turnstile site key. Never place API keys or private credentials in the repository.

## Design principles

- HTML and CSS own the composition, layout, typography, spacing, and responsive behaviour.
- Generated designs remain editable instead of being flattened into one image.
- FLUX is used for photographic or illustrative assets, not for page layout.
- Keep supplied brand assets and source files intact.
- Never invent factual claims, prices, dates, logos, contact details, or brand rules.
- Preview and review generated work before production use.

## Legacy development material

The repository retains the earlier GenClaw and Python/Chainlit prototype, plus its upstream notices and source. That prototype is not used by the GitHub Pages website or deployment workflow.

## License and upstream notices

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) for licensing and upstream provenance.
