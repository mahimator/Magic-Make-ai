# Layout Generation Research Notes

Curated implementation notes based on [Awesome Layout Generation](https://github.com/wd1511/Awesome-Layout-Generation), last checked against its 2026-12-14 index. This is a research map, not a set of production templates.

## Research that maps directly to this project

| Work | Research direction | Practical implication for Magic Make AI |
|---|---|---|
| [PosterVerse](https://doi.org/10.1609/aaai.v40i9.37656) | Full-workflow commercial-grade poster generation with HTML-based scalable typography | Keep typography live and editable; use a multi-stage HTML production workflow. |
| [PosterCopilot](https://doi.org/10.1007/978-3-032-37450-9_14) | Layout reasoning and controllable editing for professional graphic design | Plan relationships between elements and make revisions controllable rather than regenerating the whole design. |
| [PSDesigner](https://openaccess.thecvf.com/content/CVPR2026/html/Shuai_PSDesigner_Automated_Graphic_Design_with_a_Human-Like_Creative_Workflow_CVPR_2026_paper.html) | Automated graphic design with a human-like creative workflow | Separate brief understanding, art direction, composition, production and critique. |
| [Seeing is Improving](https://openaccess.thecvf.com/content/CVPR2026/html/Guo_Seeing_is_Improving_Visual_Feedback_for_Iterative_Text_Layout_Refinement_CVPR_2026_paper.html) | Visual feedback for iterative text-layout refinement | Judge the rendered preview, not only the generated HTML or coordinates; repair typography after rendering. |
| [DesignAsCode](https://doi.org/10.1145/3767308.3835962) | Structural editability and visual fidelity in graphic design generation | Preserve a structured editable representation while aiming for high visual quality. |
| [ReDesign](https://doi.org/10.1007/978-3-032-37255-0_16) | Agentic decomposition of raster designs into editable layers | Treat layer decomposition and object identity as first-class editing concerns. |
| [LedgerSVG](https://arxiv.org/abs/2612.18432) | Requirement-ledger evaluation for broad-coverage SVG generation and stateful editing | Maintain a checklist of required content and constraints across revisions; validate that edits do not silently drop requirements. |
| [PosterReward](https://openaccess.thecvf.com/content/CVPR2026/html/Lai_PosterReward_Unlocking_Accurate_Evaluation_for_High-Quality_Graphic_Design_Generation_CVPR_2026_paper.html) | Evaluation of high-quality graphic design generation | Build explicit quality checks rather than relying on a single subjective model score. |

These references are research directions. Their titles do not prove that a particular implementation detail is available in our runtime. Read the paper or project before adopting a method.

## Datasets worth understanding

- [Crello](https://huggingface.co/datasets/cyberagent/crello): layered designs with element geometry, text, images and vector elements. Useful for understanding spatial relationships and structured layout representations.
- [PKU PosterLayout](https://mipl.pku.edu.cn/PosterLayout/): poster backgrounds and text/logo/underlay layouts. Useful for poster-specific layout analysis.
- [CGL v1](https://tianchi.aliyun.com/dataset/142692): advertising posters for content-aware layout generation.
- [DocLayNet](https://huggingface.co/datasets/ds4sd/DocLayNet): document page layouts across categories. Useful for later brochures and multi-page documents, less directly applicable to promotional posters.

Do not assume dataset access grants commercial rights to original artwork or templates. In particular, Crello's layered template examples have separate original-template terms. Use the data to understand layout structure and research methods; do not redistribute source templates or use them as corporate artwork without legal review.

## Implementation principles extracted for this project

1. **Requirement ledger:** preserve the exact required text, facts, assets, format and exclusions from the brief.
2. **Content-aware planning:** choose layout based on content volume, priority, image shape and audience rather than a fixed template.
3. **Geometry with semantics:** represent each text block, image, shape and group as an independently identifiable object.
4. **Relationship-aware composition:** encode alignment, grouping, spacing, containment and overlap, not just isolated x/y coordinates.
5. **Live typography:** keep copy as text in the editable document so it can be measured, reflowed and corrected.
6. **Render-guided refinement:** render the actual artboard, inspect it, identify specific defects and revise targeted elements.
7. **Stateful revisions:** preserve object IDs and unaffected content across edits.
8. **Evidence and provenance:** retain the brief, asset sources, design plan, render and review results with each project.

## How the agent should use this reference

Use these principles to select and justify a composition for the current brief. Do not copy a paper's example poster, dataset template or commercial design. Do not claim to implement a paper's method unless the code actually does so.
