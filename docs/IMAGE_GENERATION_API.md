# Magic Make AI deployment

Magic Make AI is a static GitHub Pages frontend with a small Cloudflare Worker API. The design model generates HTML/CSS. FLUX.2 [klein] 4B is used only for image-to-image editing.

## 1. Deploy GitHub Pages

1. Open repository **Settings → Pages**.
2. Set the source to **GitHub Actions**.
3. The workflow deploys the `site/` directory from `main`.
4. The expected URL is `https://mahimator.github.io/Magic-Make-ai/`.

## 2. Create the Cloudflare Worker

Install Wrangler and authenticate:

```bash
npm install --global wrangler
wrangler login
```

From the repository root, deploy:

```bash
wrangler deploy --config worker/wrangler.toml
```

The Worker has two routes:

- `POST /api/design`: turns a text brief into editable HTML and CSS using OpenRouter.
- `POST /api/edit`: edits one to four supplied reference images using Cloudflare Workers AI and FLUX.2 [klein] 4B.
- `GET /health`: basic health check.

## 3. Configure the design model

The default design model is `z-ai/glm-5.3:free`. It is a coding and reasoning model with structured-output support. OpenRouter currently lists it as free, with a 1M-token context window. Free model endpoints are rate-limited and their availability can change. The default free-model limit is 50 requests per day and 20 requests per minute. See the [model page](https://openrouter.ai/z-ai/glm-5.3:free) and [free model limits](https://openrouter.ai/docs/api-reference/limits).

Create an OpenRouter API key and add it as a Worker secret:

```bash
wrangler secret put OPENROUTER_API_KEY --config worker/wrangler.toml
```

The model can be changed without editing the website. Change `DESIGN_MODEL` in `worker/wrangler.toml` and redeploy. The initial choice is GLM-5.3 because its current free endpoint is specifically designed for software engineering and has strong website/code-generation benchmark results. We should benchmark it against other free models using the same Magic Make prompts before treating it as permanent.

## 4. Configure Turnstile

Create a Cloudflare Turnstile widget and allow the domain `mahimator.github.io`.

Set its secret key in the Worker:

```bash
wrangler secret put TURNSTILE_SECRET --config worker/wrangler.toml
```

The site key is public and belongs in `site/assets/config.js`. The secret key must only exist as a Worker secret.

## 5. Configure the website

After deploying the Worker, edit `site/assets/config.js`:

- `workerUrl`: your deployed Worker URL, such as `https://magic-make-ai-image-api.<your-subdomain>.workers.dev`.
- `turnstileSiteKey`: the public Turnstile site key.

Commit the configuration and wait for the GitHub Pages deployment.

## 6. Optional Copilot integration

Copilot is an optional way to trigger Magic Make AI. It is not used to generate the design. Create a random server-side bearer token and store it as a Worker secret:

```bash
wrangler secret put COPILOT_API_TOKEN --config worker/wrangler.toml
```

An authenticated server-to-server request can call `POST /api/design` or `POST /api/edit` with:

`Authorization: Bearer <token>`

For `/api/design`, send JSON containing `prompt`, and optionally the existing `html` and `css` for a revision. For `/api/edit`, send multipart form data with `prompt` and `input_image_0` through `input_image_3`.

Never put the bearer token, OpenRouter key, or Turnstile secret in browser code, GitHub Pages configuration, or a public repository.

## 7. Image editing details

- Model: `@cf/black-forest-labs/flux-2-klein-4b`
- Mode: image-to-image, one to four reference images.
- Input types: PNG, JPEG, or WebP, maximum 4 MB per image.
- Output: PNG.
- The website lets the user download the edited asset or insert it into the current design.

See [Cloudflare's FLUX.2 Klein 4B model documentation](https://developers.cloudflare.com/workers-ai/models/flux-2-klein-4b/).

## Security and limits

- The Worker keeps all provider secrets server-side.
- Browser requests must pass Turnstile verification and the configured origin check.
- Copilot server-to-server requests require the bearer token.
- Generated HTML is rendered in a sandboxed iframe without scripts.
- The design model and image model have separate free-tier quotas and provider availability. Free tiers are not unlimited or guaranteed production capacity.
