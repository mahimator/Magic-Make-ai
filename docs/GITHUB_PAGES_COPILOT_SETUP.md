# GitHub Pages + Copilot Studio setup

Magic Make AI is a static website. GitHub Pages serves the interface; Microsoft Entra ID handles sign-in; the Copilot Studio agent handles the conversation and design instructions. There is no Python server or separately hosted application runtime in this deployment.

## 1. Publish the website with GitHub Pages

1. Open **Settings → Pages** in this repository.
2. Under **Build and deployment**, choose **GitHub Actions** as the source.
3. Pushes to `main` will run `.github/workflows/deploy-pages.yml`.
4. The expected project Pages URL is `https://mahimator.github.io/Magic-Make-ai/`.

The workflow publishes only the `site/` directory. The legacy Python runtime and development files are not included in the Pages artifact.

## 2. Configure the Copilot Studio agent

Create or open the design agent in [Copilot Studio](https://copilotstudio.microsoft.com/).

1. Configure the agent to use **Authenticate manually** with Microsoft Entra ID and require users to sign in.
2. Add a sign-in topic and publish the agent.
3. Configure the agent's **Custom website** channel.
4. In **Channels → Mobile app → Token Endpoint**, copy the token endpoint URL. This is the endpoint the browser uses to obtain a Direct Line token. Do not construct or guess it.
5. In **Settings → Security → Authentication**, set the token exchange URL to the full scope URI exposed by the agent authentication app registration.
6. Publish the agent after authentication changes.

For the website SSO flow, Microsoft requires two separate Entra app registrations: one for the agent's authentication and one for the website canvas. Do not reuse the same registration for both.

## 3. Register the website canvas in Microsoft Entra ID

Create a second app registration for the Magic Make AI website.

1. Add a **Single-page application (SPA)** platform.
2. Add this redirect URI (adjust if you use a custom domain):
   `https://mahimator.github.io/Magic-Make-ai/`
3. Copy its **Application (client) ID** and your **Directory (tenant) ID**.
4. In the agent authentication app registration, authorize the canvas app's client ID to use the token-exchange scope.
5. Follow Microsoft's current Copilot Studio SSO instructions for the exact supported account types, scope, and token-exchange configuration.

## 4. Add the public configuration values

Edit `site/assets/config.js` and replace the three placeholders:

- `clientId`: the **canvas app** client ID, not the agent authentication app's client ID.
- `tenantId`: the Entra tenant ID.
- `tokenEndpoint`: the exact token endpoint copied from the agent's channel configuration.

These are browser-visible identifiers and endpoint URLs. **Never put a client secret, API key, certificate, or other private credential in GitHub Pages or this repository.**

## 5. Give the agent design-generation instructions

The website's preview recognises SVG returned in a fenced code block. Add instructions similar to the following to the Copilot Studio agent:

> You are the design director for Magic Make AI. Turn the user's brief into a polished, production-minded graphic. Ask concise questions when essential information is missing. Respect supplied brand guidelines and approved assets; never invent logos, brand rules, factual claims, dates, prices, or copy. Do not claim to have used an asset unless it was actually provided or retrieved through a configured agent tool. When the brief is ready, produce a complete, self-contained SVG using the requested dimensions and include all editable text and vector shapes in the SVG. Return the final SVG inside a fenced `svg` code block. Do not use scripts, foreignObject, external resources, or remote images in the SVG. Briefly explain the design outside the code block.

The SVG preview is intentionally conservative: it removes script-capable elements and external references before displaying or exporting the result. It is a vector handoff, not a full multi-layer design editor.

To use private brand libraries or approved asset folders, connect those sources to the Copilot Studio agent through supported knowledge sources or authenticated tools. Do not upload confidential brand files into this public repository.

## 6. Test the complete flow

1. Open the GitHub Pages URL.
2. Sign in with the Microsoft account allowed to use the agent.
3. Confirm the agent connects without asking for a second sign-in.
4. Ask for a simple test graphic and confirm the agent returns a fenced SVG block.
5. Edit the SVG source, update the preview, and download the SVG.

If the chat does not connect, check the token endpoint, the two app registrations, the authorized scope, the redirect URI, the agent's authentication topic, and whether the latest agent configuration has been published.

## Microsoft references

- [Configure SSO with Microsoft Entra ID](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configure-sso?tabs=webApp)
- [Configure user authentication in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configuration-fundamentals)
- [Microsoft's Entra ID SSO sample for Copilot Studio](https://microsoft.github.io/CopilotStudioSamples/sso/entra-id/)
