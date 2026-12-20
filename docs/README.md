# Sculta Documentation

Sculta is a headless pure-Rust geometry engine with optional Python production studios. The core kernel stays small and dependency-light; higher-level media workflows live under `studios/`.

## Start here

| Goal | Documentation |
|---|---|
| Understand the repository layout and ownership boundaries | [Repository map and architecture](repository-map-and-architecture.md) |
| Set up Sculta with an AI coding agent | [Agent setup runbook](agent-setup.md) |
| Create and verify 3D geometry | [First-part tutorial](tutorials/first-part.md) |
| Connect MCP clients, CLI and constrained decoding | [Agent connection guide](how-to/connect-ai-agents.md) |
| Create, import, edit and deliver VFX/SFX | [Effects Pipeline architecture](effects-pipeline-architecture.md) |
| Use standalone VFX/SFX generators | [VFX/SFX runbook](agent-vfx-sfx-studios.md) |
| Iterate on media with inspection and QA | [VFX/SFX quality standard](effects-quality-standard.md) and [review skill](../skills/sculta-vfx-sfx-review/SKILL.md) |
| Coordinate 3D + VFX + SFX for one game event | [Creative Studio runbook](agent-creative-studio.md) |
| Plan sculpting, texture baking and game-ready exports | [Sculpt/texture runbook](agent-sculpt-texture-pipeline.md) |
| Embed the WASM engine in JS, Edge or browsers | [JS/WASM embedding](how-to/embed-wasm-js.md) |
| Deploy the optional HTTP service | [Deployment guide](how-to/deploy-http-server.md) |
| Work with units and imported meshes | [Units and mesh processing](how-to/units-and-mesh-processing.md) |

## Agent entry points

- [`AGENTS.md`](../AGENTS.md) — repository-wide coding-agent instructions.
- [`SKILL.md`](../SKILL.md) — root Sculta agent skill.
- [`llms.txt`](../llms.txt) — machine-readable repository index.
- [Agent setup](agent-setup.md) — setup and verification steps.
- [Agent VFX/SFX runbook](agent-vfx-sfx-studios.md) — media generation workflow.
- [Agent Creative Studio runbook](agent-creative-studio.md) — multi-studio event orchestration.

## Production studios

See the [studios index](../studios/README.md) for capabilities, commands and boundaries.

| Component | Responsibility |
|---|---|
| `studios/three_d/` | Geometry-driven 3D asset production |
| `studios/vfx/` | Engine-neutral VFX recipes and flipbook rendering |
| `studios/sfx/` | Procedural sound recipes and WAV rendering |
| `studios/effects_pipeline/` | Persistent projects, timeline, imports, render jobs, browser UI and human review |
| `studios/review/` | Media inspection, telemetry, comparisons and revision QA |
| `studios/templates/` | Reusable event recipes |
| `studios/creative_studio.py` | Cross-studio event orchestration |

## Integrations and reusable skills

- [Bloxbot adapter](../integrations/bloxbot/README.md) — panel adapter and MCP configuration; mounting it into a separate Bloxbot application still requires that application's source repository.
- [Agent integration configs](../integrations/agents/README.md) — generic MCP setup.
- [Skills](../skills/) — reusable focused agent workflows.
- [Examples](../examples/) — runnable recipes and sample projects.

## Reference and design

- [CLI reference](reference/cli.md)
- [Language and formats](reference/language-and-formats.md)
- [MCP, JS and HTTP APIs](reference/apis.md)
- [Architecture explanation](explanation/architecture.md)
- [Why Sculta exists](explanation/why-sculta.md)
- [Contributor blueprints](../contribute/README.md)
- [Roadmap](../ROADMAP.md)

## Verification reports

Historical benchmark and engineering reports are retained at their original paths:
[Extended benchmarks](EXTENDED_BENCHMARK_REPORT.md) · [Verification report](VERIFICATION_REPORT.md) · [Phase 1 architecture audit](PHASE1_ARCHITECTURE_AUDIT.md) · [Phase 1 baseline](PHASE1_BASELINE_REPORT.md) · [Language ablation](PHASE2_LANGUAGE_ABLATION.md) · [Autoresearch log](AUTORESEARCH_HILLCLIMB.md).

## Contribution rule

Update the nearest README, this documentation hub, the relevant skill and a runnable example whenever a public workflow changes. Do not describe a feature as integrated or production-ready until the end-to-end workflow has been tested.