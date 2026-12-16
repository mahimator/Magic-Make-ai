(() => {
  "use strict";

  const config = window.MAGIC_MAKE_CONFIG || {};
  const $ = (id) => document.getElementById(id);
  const signInButton = $("sign-in");
  const gateSignInButton = $("gate-sign-in");
  const signOutButton = $("sign-out");
  const gate = $("chat-gate");
  const chat = $("webchat");
  const status = $("agent-status");
  const connection = $("connection-indicator");
  const accountName = $("account-name");
  const setupHint = $("setup-hint");
  const preview = $("design-preview");
  const emptyCanvas = $("canvas-empty");
  const editorPanel = $("editor-panel");
  const svgSource = $("svg-source");
  const canvasSize = $("canvas-size");

  const isConfigured = (value) => typeof value === "string" && value.trim() !== "" && !value.startsWith("YOUR_");
  const hasAuthConfig = isConfigured(config.clientId) && isConfigured(config.tenantId);
  const hasAgentConfig = isConfigured(config.tokenEndpoint);
  let msalInstance = null;
  let currentAccount = null;
  let previewUrl = null;
  let directLineInstance = null;

  function setConnection(label, connected) {
    connection.lastChild.textContent = " " + label;
    connection.classList.toggle("is-connected", Boolean(connected));
  }

  function setSignedIn(account) {
    currentAccount = account || null;
    const signedIn = Boolean(currentAccount);
    accountName.textContent = signedIn ? (currentAccount.name || currentAccount.username) : "Guest session";
    signInButton.hidden = signedIn;
    signOutButton.hidden = !signedIn;
    gate.hidden = signedIn && hasAgentConfig;
    chat.hidden = !(signedIn && hasAgentConfig);
    if (signedIn) {
      setConnection("Microsoft connected", true);
      status.textContent = hasAgentConfig ? "Connected to your design agent" : "Microsoft connected · agent setup required";
    } else {
      setConnection("Not connected", false);
      status.textContent = "Waiting for Microsoft sign-in";
    }
  }

  function showSetupMessage() {
    if (!hasAuthConfig) {
      setupHint.textContent = "Setup needed: add the Canvas App client ID and Entra tenant ID in site/assets/config.js.";
      signInButton.textContent = "Microsoft sign-in not configured";
      signInButton.disabled = true;
      gateSignInButton.disabled = true;
    } else if (!hasAgentConfig) {
      setupHint.textContent = "Microsoft sign-in is configured. Add the Copilot Studio token endpoint to site/assets/config.js to connect the agent.";
    }
  }

  async function initializeAuth() {
    if (!hasAuthConfig || !window.msal) {
      showSetupMessage();
      return;
    }

    msalInstance = new msal.PublicClientApplication({
      auth: {
        clientId: config.clientId,
        authority: "https://login.microsoftonline.com/" + config.tenantId
      },
      cache: {
        cacheLocation: "sessionStorage",
        storeAuthStateInCookie: false
      }
    });

    try {
      await msalInstance.handleRedirectPromise();
      const accounts = msalInstance.getAllAccounts();
      if (accounts.length) {
        currentAccount = accounts[0];
        msalInstance.setActiveAccount(currentAccount);
        setSignedIn(currentAccount);
        if (hasAgentConfig) await renderChatWidget();
      } else {
        setSignedIn(null);
      }
    } catch (error) {
      console.error("Microsoft authentication initialization failed:", error);
      status.textContent = "Sign-in could not be restored. Please sign in again.";
      setSignedIn(null);
    }
  }

  async function signIn() {
    if (!msalInstance) return;
    try {
      const response = await msalInstance.loginPopup({ scopes: ["openid", "profile"] });
      currentAccount = response.account;
      msalInstance.setActiveAccount(currentAccount);
      setSignedIn(currentAccount);
      if (!hasAgentConfig) {
        status.textContent = "Microsoft connected. Copilot Studio endpoint is not configured yet.";
        return;
      }
      await renderChatWidget();
    } catch (error) {
      console.error("Microsoft sign-in failed:", error);
      status.textContent = error && error.message ? error.message : "Microsoft sign-in failed.";
    }
  }

  async function signOut() {
    if (!msalInstance || !currentAccount) return;
    try {
      await msalInstance.logoutPopup({ account: currentAccount });
      if (directLineInstance && typeof directLineInstance.end === "function") directLineInstance.end();
      directLineInstance = null;
      currentAccount = null;
      chat.replaceChildren();
      setSignedIn(null);
    } catch (error) {
      console.error("Microsoft sign-out failed:", error);
      status.textContent = "Sign-out could not be completed.";
    }
  }

  function getOAuthCardResourceUri(activity) {
    const attachment = activity && activity.attachments && activity.attachments[0];
    if (attachment &&
        attachment.contentType === "application/vnd.microsoft.card.oauth" &&
        attachment.content &&
        attachment.content.tokenExchangeResource) {
      return attachment.content.tokenExchangeResource.uri;
    }
    return null;
  }

  async function exchangeToken(resourceUri) {
    if (!msalInstance || !currentAccount || !resourceUri) return null;
    try {
      const response = await msalInstance.acquireTokenSilent({
        account: currentAccount,
        scopes: [resourceUri]
      });
      return response.accessToken;
    } catch (error) {
      console.warn("Silent token exchange was not available:", error);
      return null;
    }
  }

  async function fetchDirectLineToken() {
    const response = await fetch(config.tokenEndpoint, {
      method: "GET",
      headers: { "Accept": "application/json" },
      cache: "no-store",
      credentials: "omit"
    });
    if (!response.ok) throw new Error("Copilot Studio token endpoint returned HTTP " + response.status + ".");
    const payload = await response.json();
    if (!payload || !payload.token) throw new Error("The Copilot Studio token endpoint did not return a token.");
    return payload.token;
  }

  async function renderChatWidget() {
    if (!currentAccount || !hasAgentConfig) return;
    if (!window.WebChat) {
      status.textContent = "Microsoft Web Chat could not be loaded. Check your connection and refresh.";
      return;
    }

    status.textContent = "Connecting to Copilot Studio…";
    chat.hidden = false;
    gate.hidden = true;
    chat.replaceChildren();

    try {
      const token = await fetchDirectLineToken();
      const userId = currentAccount.localAccountId
        ? currentAccount.localAccountId.substring(0, 36)
        : "magicmake-" + Math.random().toString(36).slice(2, 18);
      const directLine = window.WebChat.createDirectLine({ token });
      directLineInstance = directLine;

      const store = window.WebChat.createStore({}, ({ dispatch }) => next => action => {
        if (action.type === "DIRECT_LINE/CONNECT_FULFILLED") {
          dispatch({
            type: "DIRECT_LINE/POST_ACTIVITY",
            meta: { method: "keyboard" },
            payload: {
              activity: {
                type: "event",
                name: "startConversation",
                channelData: { postBack: true }
              }
            }
          });
        }

        if (action.type === "DIRECT_LINE/INCOMING_ACTIVITY") {
          const activity = action.payload && action.payload.activity;
          const text = activity && typeof activity.text === "string" ? activity.text : "";
          if (activity && activity.from && activity.from.role === "bot") {
            const svg = extractSvg(text);
            if (svg) showDesign(svg);
            const resourceUri = getOAuthCardResourceUri(activity);
            if (resourceUri) {
              exchangeToken(resourceUri).then((accessToken) => {
                if (!accessToken) {
                  next(action);
                  return;
                }
                directLine.postActivity({
                  type: "invoke",
                  name: "signin/tokenExchange",
                  value: {
                    id: activity.attachments[0].content.tokenExchangeResource.id,
                    connectionName: activity.attachments[0].content.connectionName,
                    token: accessToken
                  },
                  from: { id: userId, name: currentAccount.name || currentAccount.username, role: "user" }
                }).subscribe(
                  (id) => { if (id === "retry") next(action); },
                  () => next(action)
                );
              });
              return;
            }
          }
        }
        return next(action);
      });

      window.WebChat.renderWebChat({
        directLine,
        store,
        userID: userId,
        username: currentAccount.name || currentAccount.username,
        locale: "en-US",
        styleOptions: {
          bubbleBorderRadius: 16,
          bubbleFromUserBorderRadius: 16,
          backgroundColor: "transparent",
          sendBoxBackground: "#171923",
          sendBoxTextColor: "#f4f4f8",
          sendBoxBorderTop: "1px solid rgba(255,255,255,.08)",
          sendBoxPlaceholderColor: "#85889a",
          primaryFont: "Inter, Segoe UI, sans-serif",
          accent: "#9b8cff",
          suggestedActionBorderRadius: 12,
          suggestedActionBackgroundColor: "#202231",
          suggestedActionTextColor: "#e7e5f4",
          hideUploadButton: false
        }
      }, chat);
      status.textContent = "Connected to your design agent";
      setConnection("Copilot connected", true);
    } catch (error) {
      console.error("Copilot Studio connection failed:", error);
      status.textContent = error && error.message ? error.message : "Could not connect to Copilot Studio.";
      chat.hidden = true;
      gate.hidden = false;
      setupHint.textContent = "The website is signed in, but the Copilot Studio connection failed. Check the token endpoint, agent publication, and channel configuration.";
      setConnection("Agent unavailable", false);
    }
  }

  function extractSvg(message) {
    if (!message) return null;
    const match = message.match(/```svg\s*([\s\S]*?)```/i);
    return match ? match[1].trim() : null;
  }

  function sanitizeSvg(source) {
    const parser = new DOMParser();
    const documentNode = parser.parseFromString(source, "image/svg+xml");
    const root = documentNode.documentElement;
    if (!root || root.localName.toLowerCase() !== "svg" || documentNode.querySelector("parsererror")) {
      throw new Error("The response did not contain valid SVG markup.");
    }

    root.querySelectorAll("script, style, foreignObject, iframe, object, embed, audio, video, image").forEach((node) => node.remove());
    root.querySelectorAll("*").forEach((element) => {
      Array.from(element.attributes).forEach((attribute) => {
        const name = attribute.name.toLowerCase();
        const value = attribute.value.trim();
        const urls = value.match(/url\\(([^)]+)\\)/gi) || [];
        const hasExternalUrl = urls.some((entry) => !/^url\\(\\s*(['"]?)#[\\w:.-]+\\1\\s*\\)$/i.test(entry));
        if (name.startsWith("on") || name === "href" || name === "xlink:href") {
          element.removeAttribute(attribute.name);
        } else if ((name === "style" || name === "filter" || name === "fill" || name === "stroke") &&
          (hasExternalUrl || /expression\\s*\\(/i.test(value) || /javascript:/i.test(value))) {
          element.removeAttribute(attribute.name);
        }
      });
    });
    root.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    return new XMLSerializer().serializeToString(root);
  }

  function showDesign(source) {
    try {
      const safeSvg = sanitizeSvg(source);
      svgSource.value = safeSvg;
      renderPreview(safeSvg);
      editorPanel.hidden = false;
      emptyCanvas.hidden = true;
      canvasSize.textContent = "Vector design ready";
    } catch (error) {
      console.warn("A Copilot response contained SVG that could not be previewed:", error);
      status.textContent = "Copilot replied, but its SVG could not be previewed. Ask it to return valid SVG in a fenced svg code block.";
    }
  }

  function renderPreview(source) {
    const safeSvg = sanitizeSvg(source);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    const blob = new Blob([safeSvg], { type: "image/svg+xml;charset=utf-8" });
    previewUrl = URL.createObjectURL(blob);
    preview.src = previewUrl;
    preview.hidden = false;
  }

  function downloadSvg() {
    try {
      const safeSvg = sanitizeSvg(svgSource.value);
      const url = URL.createObjectURL(new Blob([safeSvg], { type: "image/svg+xml;charset=utf-8" }));
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "magic-make-design.svg";
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      status.textContent = "Fix the SVG source before downloading.";
    }
  }

  signInButton.addEventListener("click", signIn);
  gateSignInButton.addEventListener("click", signIn);
  signOutButton.addEventListener("click", signOut);
  $("apply-svg").addEventListener("click", () => {
    try {
      renderPreview(svgSource.value);
      canvasSize.textContent = "Edited vector preview";
    } catch (error) {
      status.textContent = error.message;
    }
  });
  $("download-svg").addEventListener("click", downloadSvg);

  setSignedIn(null);
  showSetupMessage();
  initializeAuth();
})();
