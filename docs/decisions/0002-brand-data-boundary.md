# ADR 0002: Keep brand sources read-only and separate

- Status: Accepted
- Date: 2026-12-16

## Decision

The operator-configured brand source directory is read-only. The agent may index and read approved guidelines, logos, fonts, templates and images, but must not edit, rename, move or delete source files.

Derived indexes, extracted metadata, caches, generated projects, previews and exports live in separate application-controlled directories.

## Knowledge precedence

1. Explicit approved brand rules.
2. Observed patterns in approved examples.
3. General layout research and design principles.
4. Model inference, clearly labelled as uncertain.

Conflicting or ambiguous source material must be reported for human resolution.
