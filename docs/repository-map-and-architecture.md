# Repository map and contribution boundaries

This repository contains the Sculta Rust geometry kernel and optional production studios. Keep the core small: studios are opt-in Python packages and must not add dependencies to the Rust/WASM core.

## Top-level layout

| Path | Responsibility | Change policy |
|---|---|---|
| `crates/` | Pure-Rust geometry kernel, CLI and optional server crates | Keep engine-independent; add core dependencies only when essential |
| `wasm/`, `lib/`, `npm/` | WASM and JavaScript distribution | Preserve native/WASM parity and package-size constraints |
| `studios/three_d/` | Higher-level 3D asset production and verification | Calls Sculta; does not duplicate geometry kernel logic |
| `studios/vfx/` | Standalone VFX recipes, rendering, inspection and export | Engine-neutral recipe is the source of truth |
| `studios/sfx/` | Standalone SFX recipes, synthesis, inspection and export | WAV is the baseline deliverable; optional encoders stay optional |
| `studios/effects_pipeline/` | Persistent human + agent project workspace, timeline, imports, render jobs, result gallery and review gates | Orchestrates studios; must not fork their renderers |
| `studios/review/` | Media QA, proxy/final review, telemetry and revision loop | Reviews outputs; must not silently approve or overwrite source |
| `studios/templates/` | Reusable event/project recipes | Version templates and validate schemas |
| `studios/creative_studio.py` | Cross-studio event orchestration | Keep orchestration thin and manifests deterministic |
| `integrations/` | Host-specific adapters and MCP client configuration | Adapter only; do not claim a host app is integrated unless its source is in this repo |
| `skills/` | Agent Skills | Each skill needs a clear trigger, inputs, workflow, output contract and failure handling |
| `examples/` | Runnable minimal examples and sample recipes | Examples should be tested in CI |
| `docs/` | Architecture, runbooks, references and decisions | Link from the docs hub; avoid duplicate instructions |
| `scripts/` | Build, packaging, release and maintenance scripts | Prefer deterministic, idempotent scripts |
| `.github/workflows/` | CI, smoke tests and release automation | CI should test the supported Python, Rust and npm surfaces |

## Production flow

Use the smallest suitable path:

1. **Single asset:** VFX or SFX studio CLI/MCP.
2. **Multi-layer event:** Creative Studio orchestrates 3D + VFX + SFX and writes a manifest.
3. **Persistent project / human collaboration:** Effects Pipeline owns project state, imports, timeline, jobs, result gallery and review status.
4. **Quality iteration:** Review Studio inspects a rendered revision, reports actionable findings and produces a new revision; a human makes final approval.
5. **Engine handoff:** Export engine-neutral source assets plus optional starter adapters. Validate adapters inside the target engine before describing them as production-ready.

The layers should call downwards, never sideways into duplicated implementations:
`human UI / agent skills → effects pipeline or creative orchestrator → VFX, SFX, 3D and review services → files + manifests`.

## Canonical commands

From the repository root:

```bash
# Python studio test suite
python -m unittest discover -s studios -p 'test_*.py' -v

# Syntax check
python -m compileall -q studios scripts

# Human Effects Studio
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765

# Unified Effects MCP (stdio)
python -m studios.effects_pipeline.mcp_server

# Standalone universal MCP servers
python -m studios.vfx.mcp_server
python -m studios.sfx.mcp_server

# Build portable studio bundle
python scripts/build_universal_studios_zipapp.py
```

Install the optional studio package with `python -m pip install -e .`. FFmpeg/FFprobe-dependent review or codec features must detect missing executables and report a clear actionable error; basic PNG/WAV workflows must remain available without them.

## Repository hygiene rules

- Do not move or rename existing public paths as part of a cleanup-only change. Add compatibility shims and migrate callers in a separate, tested change.
- Keep one canonical implementation per renderer, schema, template loader and MCP transport.
- Keep generated output, caches, virtual environments, build products and user media out of Git. Persist user projects under the configured output directory, not inside the source tree.
- Keep secrets, API tokens, local absolute paths and user media out of commits and logs.
- Every media result must have a manifest receipt: relative path, media type, byte size, SHA-256, dimensions/sample rate and duration where applicable.
- Never fabricate media size by padding. Large deliverables must contain real resolution, frames, samples, stems or source media.
- Human review is an explicit state transition. Agents may recommend; they cannot self-approve.
- Update the nearest README, docs hub, skill and runnable example when public behavior changes.
- New functionality must include unit tests plus an end-to-end smoke test at the integration boundary.
- Keep claims aligned with tested behavior. Label engine adapters as starter scaffolds until verified in the actual engine.

## Pull-request integration policy

The VFX/SFX work is split across feature branches. Integrate in dependency order and verify each merge before proceeding:

1. Shared production pipeline and human UI.
2. Universal standalone VFX/SFX MCP recipes and exports.
3. Review/iteration service and its agent workflow.
4. Cross-system integration, documentation consolidation and full clean-checkout CI.

Before merging overlapping branches, compare their file sets and diffs, identify duplicate implementations, and preserve a single canonical source for each capability. Do not merge merely because GitHub reports a branch as mergeable. A mergeable flag is not a test result.
