# Sculta Documentation

Sculta (`v0.4.7`) is a headless, pure-Rust 3D polyhedral modeling engine built for AI agents, edge runtimes, CI pipelines, and developers. It runs through a native CLI (`sculta`), a zero-dependency universal npm WASM package (`sculta` for Node.js, Cloudflare Workers, Edge, and browsers), an MCP stdio server (`sculta-mcp` / `sculta-mcp`), an opt-in HTTP microservice (`sculta-server`), and an offline Python sandbox kit (`sandbox/sculta.py`).

```mermaid
flowchart LR
  subgraph Callers
    A["AI Agent (MCP / CLI)"]
    B["JS / Edge / Browser App"]
    C["HTTP Client / Sandbox"]
  end
  subgraph Surfaces["Runtime Surfaces"]
    S1["sculta-cli / sculta-mcp"]
    S2["sculta (WASM / workerd / edge)"]
    S3["sculta-server (HTTP / scratch)"]
  end
  subgraph Core["Shared Pure-Rust Core"]
    L["sculta-lang (Pipe / DSL / GBNF)"]
    K["sculta-core (f64 PolyMesh + CoW + Invariants)"]
  end
  subgraph Outputs["Verified Artifacts"]
    O1["GLB / STEP / 3MF / STL / OBJ"]
    O2["4-View PNG / 3-View SVG"]
  end
  A --> S1
  A --> S2
  B --> S2
  C --> S3
  S1 --> L
  S2 --> L
  S3 --> L
  L --> K
  K --> O1
  K --> O2
```

## Choose a starting point

| If you want to... | Start here |
| --- | --- |
| Plan high-poly sculpting, displacement, UVs, PBR baking and game-ready export | [Sculpt & texture agent runbook](agent-sculpt-texture-pipeline.md) and [companion architecture blueprint](../contribute/sculta-sculpt.md) (initial opt-in CPU crate implemented; full baking pipeline remains in progress) |\n| Let a coding agent install and verify Sculta for you | [Agent-driven setup runbook (`docs/agent-setup.md`)](agent-setup.md) |
| Create, import, edit and deliver VFX + SFX with humans and agents | [Effects Pipeline architecture](effects-pipeline-architecture.md), [human editor skill](../skills/sculta-effects-human-studio/SKILL.md), and [agent skill](../skills/sculta-effects-pipeline/SKILL.md) |
| Build and verify your first 3D part from scratch | [Tutorial: Build your first watertight part](tutorials/first-part.md) |
| Connect Claude Code, Cursor, Codex, ChatGPT VM, or a local LLM | [How to connect AI agents (MCP, CLI, GBNF, and Sandboxes)](how-to/connect-ai-agents.md) |
| Embed `sculta` in Node.js, Cloudflare Workers, Edge, or browsers | [How to embed sculta in JS, Edge, and Browsers](how-to/embed-wasm-js.md) |
| Deploy to AWS, Cloudflare, Docker, `boat.dev`, or air-gapped VMs | [How to deploy Sculta (HTTP, Docker, Cloud, and Sandboxes)](how-to/deploy-http-server.md) |
| Model in millimeters/inches or clean up existing meshes | [How to work with units and process existing meshes](how-to/units-and-mesh-processing.md) |
| Look up CLI flags, exit codes, and native vs WASM parity | [Reference: CLI (sculta and sculta)](reference/cli.md) |
| Look up `Sculta-Pipe`, `Sculta-DSL`, spec topics, and formats | [Reference: Language, units, and formats](reference/language-and-formats.md) |
| Look up MCP tool schemas, JS/TS/Edge API, and HTTP endpoints | [Reference: MCP, JS/TS, and HTTP APIs](reference/apis.md) |
| Understand why Sculta uses polyhedral invariants and strict budgets | [Explanation: Why Sculta exists](explanation/why-sculta.md) |
| Understand the 6-crate workspace and transactional kernel | [Explanation: Architecture](explanation/architecture.md) |

## Agent entry points

These root files are packaged inside the `sculta` npm tarball and tuned for coding agents:

- [`docs/agent-setup.md`](agent-setup.md): Self-contained interactive setup runbook for coding agents (with truncation guard and per-step checks).
- [`SKILL.md`](../SKILL.md): Drop-in agent skill with five smoke-tested `Sculta-Pipe` recipes.
- [`AGENTS.md`](../AGENTS.md): Compact agent workflow rules and CLI/MCP invocation guide.
- [`agent-sculpt-texture-pipeline.md`](agent-sculpt-texture-pipeline.md): Capability-gated sculpt, displacement, UV, PBR bake, LOD and export workflow.\n- [`sculta-sculpt-studio`](../skills/sculta-sculpt-studio/SKILL.md): Dedicated sculpt/texture agent skill (planned companion capability; must check actual availability).\n- [`agent-vfx-sfx-studios.md`](agent-vfx-sfx-studios.md): Runbook for generating visual effects and sound assets.
- [`studios/`](../studios/README.md): 3D, VFX and SFX tools, usage guides and tests.
- [`sculta-3d-studio`](../skills/sculta-3d-studio/SKILL.md): Dedicated 3D geometry agent skill.
- [`sculta-vfx-studio`](../skills/sculta-vfx-studio/SKILL.md) / [`sculta-sfx-studio`](../skills/sculta-sfx-studio/SKILL.md): Dedicated VFX and SFX agent skills.
- [`agent-creative-studio.md`](agent-creative-studio.md): Shared workflow coordinating 3D + VFX + SFX assets under one event ID.
- [`sculta-creative-studio`](../skills/sculta-creative-studio/SKILL.md): One agent skill for the complete three-studio pipeline.
- [Creative Studio example](../examples/creative-studio/README.md): Runnable multi-layer impact event brief.
- [`llms.txt`](../llms.txt): Self-contained machine-readable language cheat sheet and repository index.
- [`grammar/sculta_pipe.gbnf`](../grammar/sculta_pipe.gbnf): Formal GBNF grammar for constrained local-LLM decoding.

## Contributor docs and blueprints

- [`contribute/sculta-sculpt.md`](../contribute/sculta-sculpt.md): Opt-in high-poly sculpt and PBR texture pipeline architecture proposal.\n- [`CONTRIBUTING.md`](../CONTRIBUTING.md): Hard budgets for binary size, MCP tokens, strict manifoldness, and opt-in crates.
- [`ROADMAP.md`](../ROADMAP.md): Project roadmap and milestone status.
- [`contribute/README.md`](../contribute/README.md): Design blueprints for planned opt-in addons (`sculta-print`, `sculta-ue`, craftsmanship, retopology feasibility).

## Archived benchmark and engineering reports

Historical phase reports and verification records remain at their original paths:

- [Extended Benchmark Report (12 models across 10 labs)](EXTENDED_BENCHMARK_REPORT.md)
- [Independent Automated Verification Report](VERIFICATION_REPORT.md)
- [Phase 1.1: Blender 5.3 Architecture Audit](PHASE1_ARCHITECTURE_AUDIT.md)
- [Phase 1.2: Headless Blender Baseline Report](PHASE1_BASELINE_REPORT.md)
- [Phase 2.4: Command Language Ablation](PHASE2_LANGUAGE_ABLATION.md)
- [Autoresearch Hill-Climb Log](AUTORESEARCH_HILLCLIMB.md)
- [Interactive HTML Showcase (`docs/showcase.html`)](showcase.html)

## Human + agent Effects Pipeline

- [Effects Pipeline architecture](effects-pipeline-architecture.md): shared projects, API/MCP, browser editor, large-file delivery and Bloxbot integration.
- [Effects Pipeline skill](../skills/sculta-effects-pipeline/SKILL.md): required agent result handoff for both VFX and SFX.
- [Human Studio skill](../skills/sculta-effects-human-studio/SKILL.md): artist timeline, import, audition and approval workflow.
- [Bloxbot Effects skill](../skills/sculta-bloxbot-effects/SKILL.md): Bloxbot-specific shared project/result contract.
- [Bloxbot adapter](../integrations/bloxbot/README.md): drop-in panel + MCP configuration.

## Effects Director skill\n\n- [VFX/SFX quality standard](effects-quality-standard.md): art-direction, temporal coherence, sound layering, QA gates and research references.\n- [Effects Template Forge skill](../skills/sculta-effects-template-forge/SKILL.md): create and validate event templates.\n- [VFX/SFX review skill](../skills/sculta-vfx-sfx-review/SKILL.md): inspect PNG atlases, audio telemetry and revisions.

See skills/sculta-effects-director/SKILL.md for cross-studio art direction and visual/audio review gates.
