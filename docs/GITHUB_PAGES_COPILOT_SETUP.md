# GitHub Pages setup

Magic Make AI no longer uses Copilot Studio as its design engine. The current product is a prompt-to-editable-HTML/CSS design workspace, with FLUX.2 Klein 4B used separately for image editing.

For the current architecture and deployment steps, see [IMAGE_GENERATION_API.md](IMAGE_GENERATION_API.md).

Microsoft Copilot may optionally call the Cloudflare Worker API using a server-side bearer token. It is not required to use the website and its credentials must never be placed in browser code.
