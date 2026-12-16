# Architecture

Magic Make AI is an autonomous graphic-design production agent. The model acts as creative director and orchestrator; specialised tools perform asset discovery, composition, rendering, inspection, repair and export.

## Runtime layers

1. **Agent runtime:** conversation state, planning, tool selection, execution, event stream and traceable sessions. Initially inherited from GenClaw.
2. **Brief perception:** extract deliverable type, audience, content, constraints, required text, aspect ratio and unresolved questions.
3. **Design intelligence:** brand knowledge, layout research, art direction and specialist skills.
4. **Asset intelligence:** search configured approved asset directories. Source directories are read-only.
5. **Editable document model:** stable object IDs, artboard dimensions, geometry, z-order, styles, text and asset references.
6. **Renderers:** SVG and HTML/CSS initially, behind a common interface.
7. **Visual QA:** inspect previews for legibility, hierarchy, clipping, alignment, asset correctness and brand compliance.
8. **Delivery:** PDF and PNG plus SVG/HTML and structured editable source.

## Canonical design document

A design is not just a bitmap. The canonical artifact should be a structured document containing a fixed artboard, named layers, stable element IDs, geometry, transforms, typography, fills, strokes, clipping, asset provenance, layout constraints and revision metadata.

Renderers consume this document. Revisions patch targeted objects and preserve unrelated objects.

## Brand authority

Brand sources are configured by the operator and treated as read-only. Extracted knowledge is stored separately.

Classify instructions as **Explicit** (directly stated in approved sources), **Observed** (repeated pattern in approved examples), or **Inferred** (uncertain interpretation).

Explicit rules outrank observed patterns; observed patterns outrank generic design research. Conflicts, missing fonts, unclear asset approval or outdated guidance must be surfaced rather than silently resolved.

## Reliability

- Never invent company facts, dates, claims, logos or approved imagery.
- Never modify source brand files or silently substitute unapproved assets.
- Keep secrets out of Git.
- Keep model providers and renderers replaceable.
- Record tool calls and artifact provenance.
- Validate output files and preserve intermediate artifacts for debugging.
