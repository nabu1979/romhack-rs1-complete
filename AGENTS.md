# Agent operating rules

## Source of truth

Treat this repository as the durable project state. Do not rely on prior AI conversation history as the sole source of truth.

Keep these categories distinct:

- user-approved specification
- confirmed technical fact
- hypothesis / unresolved question
- implementation choice
- manual validation result

Do not promote a hypothesis or an implementation convenience into specification.

## Roles

### Chat
Requirements, specification decisions, design review, and interpretation of results.

### Work
Investigate unknowns. Prefer producing reproducible evidence, scripts, offsets, hashes, logs, and concise findings under `research/`.

### Codex
Implement from approved specifications and confirmed findings. Maintain reproducible builders, tests, manifests, and documentation. If an unknown materially affects correctness, record it under `research/open/` rather than silently deciding the specification.

### Human + Mesen
Perform emulator-level dynamic validation when requested. Codex should provide the local ROM/state artifacts, exact operation steps, expected outcome, and pass/fail criteria.

## Safety for ROM inputs

Do not commit original or generated ROM images. Do not commit copyrighted extracted assets unless explicitly approved. Prefer hashes, patches/build scripts, manifests, and reproduction instructions.

## Handoff discipline

A session should leave the repository in a state another session can resume from. Prefer small commits with clear intent. Record unresolved blockers explicitly.
