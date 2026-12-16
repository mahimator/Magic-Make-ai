# Magic Make AI

**Magic Make AI is a browser-based graphic design workspace hosted on GitHub Pages and powered by a Microsoft Copilot Studio agent.**

The website provides Microsoft sign-in, a Copilot Studio conversation, an SVG preview canvas, direct SVG source editing, and SVG export. GitHub Pages serves the frontend. Microsoft Entra ID handles authentication. Copilot Studio provides the agent intelligence and design-generation instructions.

## Product architecture

- **Website:** static HTML, CSS, and JavaScript in `site/`, deployed directly from GitHub Pages.
- **Identity:** Microsoft Entra ID using MSAL in the browser.
- **Agent:** Microsoft Copilot Studio over Direct Line, with Entra ID single sign-on.
- **Design output:** the agent returns self-contained SVG in a fenced `svg` code block. The website sanitizes it, previews it, lets the user edit its source, and exports the SVG.
- **Hosting:** GitHub Pages and GitHub Actions. No local Python server or separate application host is required.

## Setup

Follow [the GitHub Pages and Copilot Studio setup guide](docs/GITHUB_PAGES_COPILOT_SETUP.md).

The browser configuration lives in `site/assets/config.js`. It contains public app identifiers and the Copilot Studio token endpoint only. Never add client secrets or private credentials to the repository.

## Design principles

- Respect supplied brand guidelines and approved assets.
- Never invent facts, dates, prices, logos, slogans, brand rules, or approved assets.
- Keep source brand files read-only.
- Prefer editable vector output over flattened-only graphics.
- Review generated designs before production use.

## Legacy development material

The repository currently retains the earlier GenClaw and Python/Chainlit prototype, plus its upstream notices and source. That prototype is not used by the GitHub Pages website or its deployment workflow. The hosted product path is the static website in `site/`.

## License and upstream notices

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) for licensing and upstream provenance.
