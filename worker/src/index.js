const MODEL_ID = "@cf/black-forest-labs/flux-2-klein-4b";
const MAX_BODY_BYTES = 20 * 1024 * 1024;
const MAX_IMAGE_BYTES = 4 * 1024 * 1024;
const MAX_PROMPT_LENGTH = 2400;
const MAX_IMAGES = 4;

function json(data, status, headers = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...headers }
  });
}

function corsHeaders(request, env) {
  const origin = request.headers.get("Origin");
  const allowed = new Set([
    env.ALLOWED_ORIGIN || "https://mahimator.github.io",
    "http://localhost:8788",
    "http://127.0.0.1:8788"
  ]);
  if (!origin || !allowed.has(origin)) return {};
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

async function verifyTurnstile(token, request, env) {
  if (!env.TURNSTILE_SECRET) {
    throw new Error("Image API is not configured: TURNSTILE_SECRET is missing.");
  }
  if (!token) return false;

  const body = new URLSearchParams({
    secret: env.TURNSTILE_SECRET,
    response: token
  });
  const ip = request.headers.get("CF-Connecting-IP");
  if (ip) body.set("remoteip", ip);

  const response = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body
  });
  if (!response.ok) return false;
  const result = await response.json();
  return result.success === true;
}

function isImageFile(value) {
  return value instanceof File &&
    ["image/png", "image/jpeg", "image/webp"].includes(value.type) &&
    value.size > 0 &&
    value.size <= MAX_IMAGE_BYTES;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const cors = corsHeaders(request, env);

    if (request.method === "OPTIONS") {
      if (!cors["Access-Control-Allow-Origin"]) {
        return new Response(null, { status: 403 });
      }
      return new Response(null, { status: 204, headers: cors });
    }

    if (url.pathname === "/health" && request.method === "GET") {
      return json({ ok: true, service: "Magic Make AI image API", model: MODEL_ID }, 200, cors);
    }

    if (url.pathname !== "/api/edit" || request.method !== "POST") {
      return json({ error: "Not found." }, 404, cors);
    }

    const origin = request.headers.get("Origin");
    const expectedOrigin = env.ALLOWED_ORIGIN || "https://mahimator.github.io";
    const bearer = request.headers.get("Authorization") || "";
    const hasCopilotToken = Boolean(env.COPILOT_API_TOKEN) &&
      bearer === `Bearer ${env.COPILOT_API_TOKEN}`;

    if (origin && origin !== expectedOrigin &&
        origin !== "http://localhost:8788" &&
        origin !== "http://127.0.0.1:8788") {
      return json({ error: "Origin not allowed." }, 403, cors);
    }
    if (!origin && !hasCopilotToken) {
      return json({ error: "Server-to-server requests require an API token." }, 401);
    }

    const declaredLength = Number(request.headers.get("Content-Length") || 0);
    if (declaredLength > MAX_BODY_BYTES) {
      return json({ error: "Request is too large. Keep the total upload under 20 MB." }, 413, cors);
    }

    let incoming;
    try {
      incoming = await request.formData();
    } catch {
      return json({ error: "Expected a multipart/form-data request." }, 400, cors);
    }

    if (origin) {
      let verified = false;
      try {
        verified = await verifyTurnstile(incoming.get("cf-turnstile-response"), request, env);
      } catch (error) {
        return json({ error: error.message }, 503, cors);
      }
      if (!verified) {
        return json({ error: "Security check failed. Please retry the verification." }, 403, cors);
      }
    }

    const prompt = String(incoming.get("prompt") || "").trim();
    if (!prompt || prompt.length > MAX_PROMPT_LENGTH) {
      return json({ error: `Prompt must contain between 1 and ${MAX_PROMPT_LENGTH} characters.` }, 400, cors);
    }

    const images = [];
    for (let index = 0; index < MAX_IMAGES; index += 1) {
      const image = incoming.get(`input_image_${index}`);
      if (image === null) continue;
      if (!isImageFile(image)) {
        return json({
          error: `Image ${index + 1} must be a PNG, JPEG, or WebP file no larger than 4 MB.`
        }, 400, cors);
      }
      images.push({ index, file: image });
    }

    if (images.length === 0) {
      return json({ error: "Upload at least one reference image. This endpoint is image-to-image." }, 400, cors);
    }

    const width = Number(incoming.get("width") || 1024);
    const height = Number(incoming.get("height") || 1024);
    if (!Number.isInteger(width) || !Number.isInteger(height) ||
        width < 256 || width > 1920 || height < 256 || height > 1920) {
      return json({ error: "Image dimensions must be whole numbers between 256 and 1920 pixels." }, 400, cors);
    }

    const modelInput = new FormData();
    modelInput.append("prompt", prompt);
    modelInput.append("width", String(width));
    modelInput.append("height", String(height));
    for (const { index, file } of images) {
      modelInput.append(`input_image_${index}`, file, file.name || `reference-${index}.png`);
    }

    try {
      const serialized = new Response(modelInput);
      const result = await env.AI.run(MODEL_ID, {
        multipart: {
          body: serialized.body,
          contentType: serialized.headers.get("content-type")
        }
      });

      if (!result || typeof result.image !== "string" || !result.image) {
        return json({ error: "The image model returned an unexpected response." }, 502, cors);
      }

      return json({
        image: result.image,
        mimeType: "image/png",
        model: MODEL_ID,
        width,
        height
      }, 200, cors);
    } catch (error) {
      return json({
        error: "Image editing failed. Please retry in a moment.",
        detail: env.DEBUG_ERRORS === "true" ? String(error && error.message || error) : undefined
      }, 502, cors);
    }
  }
};
