# ADR 0001: Use GenClaw as the initial agent harness

- Status: Accepted
- Date: 2026-12-16

## Context

A new agent runtime would duplicate planning, tool-use, session and artifact infrastructure. GenClaw already provides a runnable Python agent harness with perception, planning, tool discovery, code-based scene drafting, text rendering, image tools and visual review.

## Decision

Use GenClaw as the initial code foundation. Preserve its runtime and useful tools while adapting prompts, schemas, providers and production tools for corporate graphic design.

Evaluate Editable-Design as a production subsystem, not as a second competing agent runtime.

## Consequences

- Faster path to an end-to-end prototype.
- Existing code has image-generation assumptions that must be made optional.
- Existing package naming remains temporarily unchanged.
- Upstream licences and attribution must be retained.
- Every imported subsystem must be audited before production use.
