const MODEL_ID = "@cf/black-forest-labs/flux-2-klein-4b";
const DEFAULT_DESIGN_MODEL = "z-ai/glm-5.3:free";
const DESIGN_SCHEMA = {
  type: "object",
  additionalProperties: false,
  properties: {
    title: { type: "string" },
    html: { type: "string" },
    css: { type: "string" },
    summary: { type: "string" }
  },
  required: ["title", "html", "css", "summary"]
};

const DESIGN_SYSTEM_PROMPT = `You are the senior visual designer and front-end engineer inside Magic Make AI.
Turn the user's brief into a polished, production-quality, responsive visual design implemented as HTML and CSS.

Return only a JSON object matching the supplied schema. The html field must contain BODY CONTENT ONLY, without html, head, or body tags. The css field must contain all styling needed for that content.

Design requirements:
- Make decisive visual choices. Do not return a generic template, wireframe, or a pile of cards unless the brief calls for one.
- Use strong composition, hierarchy, typography, spacing, colour, contrast, and carefully considered responsive behaviour.
- Use semantic HTML and class names. Use CSS custom properties for the main design tokens.
- The result must be self-contained and render without a build step.
- Do not use JavaScript, event handlers, forms that submit to external services, iframes, object/embed, or custom elements.
- Do not reference external scripts, stylesheets, fonts, APIs, or remote assets. Use system font stacks and CSS geometry.
- If imagery would materially improve the design, create a clearly labelled image placeholder element with a descriptive data-image-prompt attribute. Do not fake a photograph with gradients or generic CSS shapes.
- Do not invent factual claims, contact details, prices, dates, company logos, or brand names not supplied by the user. Use tasteful editable placeholder copy when information is missing.
- Do not include markdown fences around HTML or CSS.
- Keep the HTML and CSS reasonably compact but complete.
- The design will be displayed inside a sandboxed iframe. Do not attempt to escape it.
- If the user asks to revise an existing design, preserve its content and visual intent unless the requested change requires otherwise. The existing HTML and CSS will be included in the user message.`;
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
    throw new Error("Security verification is not configured: TURNSTILE_SECRET is missing.");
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
    const origin = request.headers.get("Origin");
    const expectedOrigin = env.ALLOWED_ORIGIN || "https://mahimator.github.io";

    if (request.method === "OPTIONS") {
      if (!cors["Access-Control-Allow-Origin"]) {
        return new Response(null, { status: 403 });
      }
      return new Response(null, { status: 204, headers: cors });
    }

    if (url.pathname === "/health" && request.method === "GET") {
      return json({ ok: true, service: "Magic Make AI image API", model: MODEL_ID }, 200, cors);
    }

    if (url.pathname === "/api/design" && request.method === "POST") {
      const designBearer = request.headers.get("Authorization") || "";
      const hasDesignCopilotToken = Boolean(env.COPILOT_API_TOKEN) &&
        designBearer === `Bearer ${env.COPILOT_API_TOKEN}`;
      if ((origin && origin !== expectedOrigin &&
          origin !== "http://localhost:8788" &&
          origin !== "http://127.0.0.1:8788") || (!origin && !hasDesignCopilotToken)) {
        return json({ error: "Use the configured website or an authorized Copilot integration." }, 403, cors);
      }

      const designBodyLength = Number(request.headers.get("Content-Length") || 0);
      if (designBodyLength > 140000) {
        return json({ error: "Design revision payload is too large." }, 413, cors);
      }

      let payload;
      try {
        payload = await request.json();
      } catch {
        return json({ error: "Expected a JSON request body." }, 400, cors);
      }
      const prompt = typeof payload.prompt === "string" ? payload.prompt.trim() : "";
      if (!prompt || prompt.length > 6000) {
        return json({ error: "Describe the design in 1 to 6,000 characters." }, 400, cors);
      }
      const previousHtml = typeof payload.html === "string" ? payload.html.slice(0, 60000) : "";
      const previousCss = typeof payload.css === "string" ? payload.css.slice(0, 60000) : "";

      if (origin) {
        let verified = false;
        try {
          verified = await verifyTurnstile(payload.turnstileToken, request, env);
        } catch (error) {
          return json({ error: error.message }, 503, cors);
        }
        if (!verified) {
          return json({ error: "Security check failed. Please retry the verification." }, 403, cors);
        }
      }
      if (!env.OPENROUTER_API_KEY) {
        return json({ error: "Design generation is not configured: OPENROUTER_API_KEY is missing." }, 503, cors);
      }

      const userContent = previousHtml || previousCss
        ? `User request: ${prompt}\n\nCURRENT HTML:\n${previousHtml}\n\nCURRENT CSS:\n${previousCss}\n\nRevise the existing design. Return the complete updated HTML and CSS, not a patch.`
        : prompt;

      try {
        const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${env.OPENROUTER_API_KEY}`,
            "Content-Type": "application/json",
            "HTTP-Referer": expectedOrigin,
            "X-Title": "Magic Make AI"
          },
          body: JSON.stringify({
            model: env.DESIGN_MODEL || DEFAULT_DESIGN_MODEL,
            reasoning: { effort: "high" },
            messages: [
              { role: "system", content: DESIGN_SYSTEM_PROMPT },
              { role: "user", content: userContent }
            ],
            response_format: {
              type: "json_schema",
              json_schema: {
                name: "magic_make_design",
                strict: true,
                schema: DESIGN_SCHEMA
              }
            },
            temperature: 0.7,
            max_tokens: 12000
          })
        });

        const result = await response.json();
        if (!response.ok) {
          const providerMessage = result && result.error && result.error.message;
          return json({
            error: "The design model could not complete the request.",
            detail: env.DEBUG_ERRORS === "true" ? (providerMessage || response.statusText) : undefined
          }, response.status === 429 ? 429 : 502, cors);
        }

        const content = result && result.choices && result.choices[0] &&
          result.choices[0].message && result.choices[0].message.content;
        let design;
        try {
          design = typeof content === "string" ? JSON.parse(content) : content;
        } catch {
          return json({ error: "The design model returned invalid structured output. Please retry." }, 502, cors);
        }
        if (!design || typeof design.html !== "string" || typeof design.css !== "string" ||
            typeof design.title !== "string" || typeof design.summary !== "string") {
          return json({ error: "The design model returned an incomplete design. Please retry." }, 502, cors);
        }

        return json({
          design: {
            title: design.title.slice(0, 160),
            html: design.html.slice(0, 60000),
            css: design.css.slice(0, 60000),
            summary: design.summary.slice(0, 1000)
          },
          model: env.DESIGN_MODEL || DEFAULT_DESIGN_MODEL
        }, 200, cors);
      } catch (error) {
        return json({
          error: "Design generation failed. Please retry in a moment.",
          detail: env.DEBUG_ERRORS === "true" ? String(error && error.message || error) : undefined
        }, 502, cors);
      }
    }

    if (url.pathname !== "/api/edit" || request.method !== "POST") {
      return json({ error: "Not found." }, 404, cors);
    }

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
