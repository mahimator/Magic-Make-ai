# Magic Make AI image editing API

Magic Make AI uses **FLUX.2 [klein] 4B** through Cloudflare Workers AI for image-to-image editing. The website owns the design work: layout, typography, spacing, shapes, editable elements, and export. The image model is a specialist tool for transforming supplied images and creating image assets from references.

The API is a small Cloudflare Worker. GitHub Pages continues to host the website. No local model, local server, or GPU is required.

## Model

- Provider: Cloudflare Workers AI
- Model ID: `@cf/black-forest-labs/flux-2-klein-4b`
- Mode: image-to-image with one to four reference images
- Input: multipart form data
- Output: base64-encoded PNG in the `image` response field
- The model uses a fixed four-step inference process.

Cloudflare's model documentation: https://developers.cloudflare.com/workers-ai/models/flux-2-klein-4b/

Reference images should be resized to less than 512 × 512 pixels before submission. Each uploaded file must be PNG, JPEG, or WebP and no larger than 4 MB. The API accepts up to four reference images.

## Deploy the Worker

1. Create or sign in to a Cloudflare account.
2. Install Node.js and Wrangler on your development machine:
   `npm install --global wrangler`
3. Authenticate:
   `wrangler login`
4. From the repository root, deploy:
   `wrangler deploy --config worker/wrangler.toml`

The Worker uses the Cloudflare Workers AI binding declared in `worker/wrangler.toml`. No Cloudflare API key is placed in the website or repository.

## Protect the public website endpoint

Browser requests are protected with Cloudflare Turnstile. Create a Turnstile widget for the website origin:

`https://mahimator.github.io`

Then configure the Worker secret:

`wrangler secret put TURNSTILE_SECRET --config worker/wrangler.toml`

The Turnstile site key is public and belongs in the website's public configuration. The secret key must only exist as a Worker secret.

The website origin is configured as `ALLOWED_ORIGIN` in `worker/wrangler.toml`. Update it if the site moves to a custom domain.

## Optional Copilot integration

Copilot is an optional caller, not the image model and not the website's design engine. A Copilot action can call:

`POST https://<your-worker-subdomain>.workers.dev/api/edit`

Use a server-side bearer token for server-to-server access:

`wrangler secret put COPILOT_API_TOKEN --config worker/wrangler.toml`

The caller sends multipart form data with:

- `prompt`: the requested transformation.
- `input_image_0` through `input_image_3`: one to four reference images.
- `width` and `height`: optional output dimensions, from 256 to 1920.
- `Authorization: Bearer <token>`: required for requests without a browser Origin header.

Never put the Copilot bearer token or Turnstile secret in GitHub Pages configuration, JavaScript, HTML, or a public repository.

## API response

A successful response is JSON:

```json
{
  "image": "<base64 PNG data>",
  "mimeType": "image/png",
  "model": "@cf/black-forest-labs/flux-2-klein-4b",
  "width": 1024,
  "height": 1024
}
```

The website converts the base64 payload into a PNG preview and can then place that asset into the editable design.

## Routes

- `GET /health`: service and model health information.
- `POST /api/edit`: image-to-image editing.

The API rejects requests without at least one reference image. It does not expose a text-to-image-only route.
