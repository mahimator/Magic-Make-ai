# Roadmap

## M0: Foundation
- [x] Establish the Magic Make AI repository.
- [x] Import the GenClaw agent runtime and retain its MIT licence.
- [x] Vendor the Editable-Design poster starter, editor, scripts and Apache-2.0 notices.
- [x] Add architecture, provenance, skills and development documentation.
- [x] Add CI and unit tests for the first poster tools.
- [ ] Complete dependency, security and runtime audit.

## M1: Stabilise the inherited harness
- [x] Map the agent loop, tool registry, perception, sessions and artifact lifecycle at a first-pass level.
- [x] Add project-local skills and load them into the system prompt.
- [x] Add read-only brand asset search and safe asset import.
- [ ] Isolate all model-provider configuration behind clean adapters.
- [ ] Make legacy image-generation assumptions optional throughout the inherited tools.
- [ ] Rename the public Python package without breaking imports.

## M2: Editable poster production
- [x] Vendor a fixed-canvas editable HTML poster starter and layer editor.
- [x] Add poster project creation and a fixed-canvas contract check.
- [x] Add Chromium-based PNG rendering.
- [x] Add a single-page Chromium PDF export implementation.
- [ ] Validate PDF output on macOS and Linux browsers.
- [ ] Integrate automated visual review and targeted repair into the tool loop.
- [ ] Add deterministic visual regression tests.

## M3: Brand intelligence
- [x] Establish the read-only source-directory boundary.
- [x] Separate explicit rules, observed patterns and uncertain inferences in the design skill.
- [ ] Build document extraction and structured brand-guideline indexing.
- [ ] Add logo/font inventory and asset approval metadata.
- [ ] Add conflict detection and human approval gates.

## M4: Expand deliverables
- [ ] Social graphics and campaign variants.
- [ ] Infographics and diagrams.
- [ ] Brochures and multi-page documents.
- [ ] Presentation slides.
- [ ] Batch adaptation across aspect ratios and channels.

## M5: Production hardening
- [ ] Accessibility and text-size checks.
- [ ] Export validation and font embedding checks.
- [ ] Cost controls and provider usage reporting.
- [ ] Project versioning, reproducibility and audit trail.
- [ ] Deployment and access-control review.
