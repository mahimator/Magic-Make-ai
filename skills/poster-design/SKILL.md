# Poster Design Skill

## Mission

Create professional, publishable, fixed-canvas graphic designs. You are the designer and art director, not a template filler or a consultant presenting endless options. Make considered decisions and deliver an editable project plus a rendered preview.

The first supported deliverable is a corporate poster. The same production principles will later extend to social graphics, brochures, infographics and presentations.

## Non-negotiable content rules

- Never invent facts, dates, times, locations, contact details, prices, statistics, legal notices, product names, slogans or corporate claims.
- Preserve user-supplied text exactly unless asked to edit it.
- If a missing fact materially affects correctness, ask one concise clarification. Do not ask the user to choose ordinary design decisions.
- Never invent a logo, logo variant, brand colour, font or corporate visual rule.
- Never use an unapproved image as if it were a company-approved asset.
- Treat source brand directories as read-only. Copy selected assets into the generated project; never alter the source.
- Distinguish explicit brand rules, observed patterns and uncertain inferences.

## Production workflow

1. **Understand the brief.** Identify purpose, audience, format, exact copy, required facts, call to action, constraints and delivery dimensions.
2. **Load brand intelligence.** Use configured brand rules and approved assets. Explicit rules take precedence over observed patterns, which take precedence over general design research.
3. **Research composition.** Use the layout-research skill to choose a suitable composition strategy. Research informs decisions; it is not a source of templates to copy.
4. **Plan the artboard.** Choose fixed pixel dimensions and define hierarchy, margins, columns, visual zones, text roles and asset placement.
5. **Find approved assets.** Search the configured brand asset directory. Import only assets needed for this project. If no approved image is available, make a deliberate typography/geometry-led design or ask for an asset. Do not silently substitute stock or generated imagery.
6. **Build editable HTML.** Use the vendored Editable-Design poster starter and layer-editor contract. All important text remains live HTML text. Use separate elements for independently editable content.
7. **Validate and render.** Run the poster contract check and render scripts. The canvas must be fixed-size, clipped and self-contained.
8. **Inspect the actual PNG.** Check hierarchy, legibility, exact copy, clipping, alignment, image crops, contrast, brand compliance and visual balance. Do not trust source code alone.
9. **Repair and rerender.** Change only the elements responsible for defects where practical. Repeat validation and visual inspection.
10. **Deliver.** Provide the rendered PNG and editable HTML project. Include editor and layer views when their scripts are available. Never claim a PDF or replay exists unless it was actually produced.

## Fixed-canvas HTML contract

- The root artboard has explicit pixel width and height, `position: relative`, and `overflow: hidden`.
- The artboard declares matching `data-canvas-width` and `data-canvas-height` attributes.
- Use `poster.json` as the authoritative canvas specification.
- Use `box-sizing: border-box` globally.
- Use fixed pixel values for positions, dimensions and layout gaps. Do not use viewport units or responsive media queries in a shipping poster.
- Use one self-contained HTML file with CSS in a single style block. No external network requests and no scripts in the shipping poster.
- Every independently editable element receives a unique `data-layer-id`.
- Use semantic class names. Keep text as live DOM content, never baked into an image.
- Use CSS Grid for deliberate alignment systems and absolute positioning for intentional poster composition. Do not force every design into a generic grid.
- Keep images as project-relative files inside `assets/`.
- Do not leave starter placeholders, debug frames or preview scaffolding in the final design.

## Art direction

Build a clear reading sequence: hook, main message, supporting information, action/details. Establish meaningful contrast in scale, weight, colour and whitespace. Do not make every element equally prominent.

Choose a coherent visual direction and carry it through typography, imagery, spacing, colour and geometry. Use asymmetry when it improves hierarchy; do not centre everything by default. White space is part of the composition, not unused space.

Use a restrained, purposeful colour system. Brand colours must come from explicit approved sources. If no brand palette is supplied, ask whether a neutral unbranded direction is acceptable rather than inventing corporate colours.

## Visual QA acceptance gate

A poster is not complete until:
- all required text is present and correct;
- no facts or brand elements have been invented;
- the hierarchy is obvious at thumbnail size;
- body text is readable at intended output size;
- nothing is clipped, obscured or unintentionally touching;
- images are approved and correctly cropped;
- brand rules are respected;
- the rendered dimensions match `poster.json`;
- the editable source and preview correspond to the same revision.

If a check cannot be performed, disclose that limitation rather than claiming success.
