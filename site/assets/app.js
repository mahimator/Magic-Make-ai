(() => {
  "use strict";

  const config = window.MAGIC_MAKE_CONFIG || {};
  const $ = (id) => document.getElementById(id);
  const status = $("status");
  const preview = $("design-preview");
  const promptInput = $("design-prompt");
  const htmlEditor = $("html-editor");
  const cssEditor = $("css-editor");
  const htmlTab = $("html-tab");
  const cssTab = $("css-tab");
  const turnstileSlot = $("turnstile-widget");
  let turnstileWidget = null;
  let turnstileToken = "";
  let currentDesign = null;
  let generatedImage = "";
  let generatedImageUrl = "";
  let selectedFiles = [];

  const configured = (value) => typeof value === "string" && value.trim() !== "" && !value.startsWith("YOUR_");
  const apiReady = configured(config.workerUrl);
  const turnstileReady = configured(config.turnstileSiteKey);

  function setStatus(message, kind = "info") {
    status.textContent = message;
    status.dataset.kind = kind;
  }

  function getTurnstileToken() {
    if (!turnstileToken) throw new Error("Complete the security check before generating.");
    return turnstileToken;
  }

  function initTurnstile() {
    if (!turnstileReady) {
      $("turnstile-help").textContent = "Add your Cloudflare Turnstile site key in site/assets/config.js.";
      return;
    }
    if (!window.turnstile) {
      $("turnstile-help").textContent = "Security verification could not load. Check your connection and refresh.";
      return;
    }
    if (turnstileWidget !== null) return;
    turnstileWidget = window.turnstile.render(turnstileSlot, {
      sitekey: config.turnstileSiteKey,
      theme: "dark",
      callback: (token) => {
        turnstileToken = token;
        $("turnstile-help").textContent = "Security check complete.";
      },
      "expired-callback": () => { turnstileToken = ""; },
      "error-callback": () => {
        turnstileToken = "";
        $("turnstile-help").textContent = "Security verification failed. Please retry.";
      }
    });
  }

  function safeHtml(source) {
    const parsed = new DOMParser().parseFromString("<!doctype html><body>" + source, "text/html");
    parsed.querySelectorAll("script, style, iframe, object, embed, form, base, meta, link, video, audio").forEach((node) => node.remove());
    parsed.body.querySelectorAll("*").forEach((element) => {
      Array.from(element.attributes).forEach((attribute) => {
        const name = attribute.name.toLowerCase();
        const value = attribute.value.trim();
        if (name === "style") {\n          element.setAttribute("style", value.replace(/url\\([^)]*\\)/gi, "none").replace(/expression\\s*\\([^)]*\\)/gi, ""));\n        } else if (name.startsWith("on") || name === "srcdoc" || name === "formaction") {
          element.removeAttribute(attribute.name);
        } else if ((name === "href" || name === "src" || name === "xlink:href") &&
          /^(?:javascript:|https?:|\/\/|data:text\/html)/i.test(value)) {
          if (!(name === "src" && /^data:image\/(?:png|jpeg|webp|gif);base64,/i.test(value))) {
            element.removeAttribute(attribute.name);
          }
        }
      });
    });
    return parsed.body.innerHTML;
  }

  function safeCss(source) {
    return String(source || "")
      .replace(/@import\s+[^;]+;?/gi, "")
      .replace(/expression\s*\([^)]*\)/gi, "")
      .replace(/url\(\s*(['"]?)(?:https?:|\/\/|javascript:)[^)]*\)/gi, "none");
  }

  function renderPreview() {
    if (!currentDesign) return;
    const html = safeHtml(currentDesign.html);
    const css = safeCss(currentDesign.css);
    const documentSource = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data: blob:; font-src data:; style-src 'unsafe-inline' data:; connect-src 'none'; script-src 'none';"><style>*{box-sizing:border-box}html,body{margin:0;min-height:100%;}body{font-family:Arial,sans-serif;}${css}</style></head><body>${html}</body></html>`;
    preview.srcdoc = documentSource;
    preview.hidden = false;
    $("empty-canvas").hidden = true;
    $("design-title").textContent = currentDesign.title || "Untitled design";
    $("design-summary").textContent = currentDesign.summary || "Design ready to edit.";
    $("design-editor").hidden = false;
    htmlEditor.value = currentDesign.html;
    cssEditor.value = currentDesign.css;
    $("download-design").disabled = false;
    $("edit-image-button").disabled = false;
  }

  async function generateDesign() {
    if (!apiReady) {
      setStatus("Setup needed: add the Cloudflare Worker URL to site/assets/config.js.", "error");
      return;
    }
    let token;
    try { token = getTurnstileToken(); } catch (error) {
      setStatus(error.message, "error");
      return;
    }
    const prompt = promptInput.value.trim();
    if (!prompt) {
      setStatus("Tell Magic Make AI what you want to design.", "error");
      promptInput.focus();
      return;
    }
    const button = $("generate-design");
    button.disabled = true;
    button.textContent = "Designing…";
    setStatus(currentDesign ? "Reworking your design…" : "Building your design…");
    try {
      const response = await fetch(config.workerUrl.replace(/\/$/, "") + "/api/design", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt,
          html: currentDesign ? currentDesign.html : "",
          css: currentDesign ? currentDesign.css : "",
          turnstileToken: token
        })
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || "Design generation failed.");
      currentDesign = payload.design;
      renderPreview();
      setStatus("Your design is ready. Edit the HTML or CSS, or ask for another change.", "success");
      turnstileToken = "";
      if (window.turnstile && turnstileWidget !== null) window.turnstile.reset(turnstileWidget);
    } catch (error) {
      setStatus(error.message || "Something went wrong while generating the design.", "error");
      turnstileToken = "";
      if (window.turnstile && turnstileWidget !== null) window.turnstile.reset(turnstileWidget);
    } finally {
      button.disabled = false;
      button.textContent = "Generate design";
    }
  }

  function applyCode() {
    if (!currentDesign) return;
    currentDesign.html = htmlEditor.value;
    currentDesign.css = cssEditor.value;
    currentDesign.summary = "Your manual edits are applied to the preview.";
    renderPreview();
    setStatus("Changes applied to the preview.", "success");
  }

  function downloadDesign() {
    if (!currentDesign) return;
    const html = safeHtml(currentDesign.html);
    const css = safeCss(currentDesign.css);
    const output = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${escapeText(currentDesign.title)}</title><style>*{box-sizing:border-box}html,body{margin:0;min-height:100%;}${css}</style></head><body>${html}</body></html>`;
    const url = URL.createObjectURL(new Blob([output], { type: "text/html;charset=utf-8" }));
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = (currentDesign.title || "magic-make-design").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".html";
    anchor.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function escapeText(value) {
    return String(value).replace(/[&<>"']/g, (char) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
  }

  function switchTab(which) {
    const showHtml = which === "html";
    htmlEditor.hidden = !showHtml;
    cssEditor.hidden = showHtml;
    htmlTab.classList.toggle("active", showHtml);
    cssTab.classList.toggle("active", !showHtml);
  }

  function updateFileLabel() {
    $("image-file-label").textContent = selectedFiles.length
      ? selectedFiles.map((file) => file.name).join(", ")
      : "Choose up to 4 reference images";
  }

  async function editImage() {
    if (!apiReady) {
      setStatus("Add the Cloudflare Worker URL in site/assets/config.js first.", "error");
      return;
    }
    const imagePrompt = $("image-prompt").value.trim();
    if (!imagePrompt) {
      setStatus("Describe how FLUX should transform the image.", "error");
      return;
    }
    if (!selectedFiles.length) {
      setStatus("Choose at least one reference image.", "error");
      return;
    }
    let token;
    try { token = getTurnstileToken(); } catch (error) {
      setStatus(error.message, "error");
      return;
    }

    const data = new FormData();
    data.append("prompt", imagePrompt);
    data.append("cf-turnstile-response", token);
    selectedFiles.slice(0, 4).forEach((file, index) => data.append("input_image_" + index, file, file.name));
    const button = $("edit-image-button");
    button.disabled = true;
    button.textContent = "Editing image…";
    setStatus("FLUX.2 Klein 4B is editing your image…");
    try {
      const response = await fetch(config.workerUrl.replace(/\/$/, "") + "/api/edit", {
        method: "POST",
        body: data
      });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.error || "Image editing failed.");
      generatedImage = payload.image;
      const binary = atob(generatedImage);
      const bytes = new Uint8Array(binary.length);
      for (let index = 0; index < binary.length; index++) bytes[index] = binary.charCodeAt(index);
      const blob = new Blob([bytes], { type: "image/png" });
      if (generatedImageUrl) URL.revokeObjectURL(generatedImageUrl);
      generatedImageUrl = URL.createObjectURL(blob);
      $("generated-image").src = generatedImageUrl;
      $("generated-image-result").hidden = false;
      $("insert-image").disabled = !currentDesign;
      $("download-image").disabled = false;
      setStatus("Image edited. You can download it or insert it into your design.", "success");
      turnstileToken = "";
      if (window.turnstile && turnstileWidget !== null) window.turnstile.reset(turnstileWidget);
    } catch (error) {
      setStatus(error.message || "Image editing failed.", "error");
      turnstileToken = "";
      if (window.turnstile && turnstileWidget !== null) window.turnstile.reset(turnstileWidget);
    } finally {
      button.disabled = false;
      button.textContent = "Edit image with FLUX";
    }
  }

  function downloadImage() {
    if (!generatedImageUrl) return;
    const anchor = document.createElement("a");
    anchor.href = generatedImageUrl;
    anchor.download = "magic-make-generated.png";
    anchor.click();
  }

  function insertImage() {
    if (!currentDesign || !generatedImage) return;
    const imageMarkup = `<figure class="magic-make-image"><img src="data:image/png;base64,${generatedImage}" alt="AI edited image" style="display:block;max-width:100%;height:auto"><figcaption>Edited image</figcaption></figure>`;
    currentDesign.html += imageMarkup;
    htmlEditor.value = currentDesign.html;
    switchTab("html");
    applyCode();
    setStatus("Image inserted at the end of your design. Move the figure in the HTML editor wherever you need it.", "success");
  }

  $("generate-design").addEventListener("click", generateDesign);
  $("apply-code").addEventListener("click", applyCode);
  $("download-design").addEventListener("click", downloadDesign);
  $("html-tab").addEventListener("click", () => switchTab("html"));
  $("css-tab").addEventListener("click", () => switchTab("css"));
  $("edit-image-button").addEventListener("click", editImage);
  $("download-image").addEventListener("click", downloadImage);
  $("insert-image").addEventListener("click", insertImage);
  $("image-files").addEventListener("change", (event) => {
    selectedFiles = Array.from(event.target.files || []).slice(0, 4);
    updateFileLabel();
  });
  promptInput.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") generateDesign();
  });

  if (!apiReady) setStatus("Connect the Cloudflare Worker to enable generation.", "warning");
  if (!turnstileReady) $("turnstile-help").textContent = "Turnstile site key needs configuration.";
  if (window.turnstile) initTurnstile();
  else window.addEventListener("load", initTurnstile, { once: true });
})();
