# Skill Authoring Research Sources

Research checked: 2026-12-20. Re-check primary sources before major format changes.

## Primary guidance

- Agent Skills, best practices: https://agentskills.io/ (authoring guidance mirrored in https://github.com/agentskills/agentskills/blob/main/docs/skill-creation/best-practices.mdx)
  - Ground skills in real expertise, refine through execution, scope each skill coherently, conserve context, use progressive disclosure and calibrate prescriptiveness to task fragility.
- Agent Skills specification: https://agentskills.io/specification
  - Portable folder structure, YAML frontmatter and metadata constraints.
- OpenAI Codex skills: https://developers.openai.com/codex/skills
  - Codex skill discovery and packaging behavior; verify platform-specific details before relying on them.

## Evaluation and iteration references

- Agent skill evaluation practices: https://github.com/nyosegawa/skills/blob/main/agent-skill-best-practices.md
  - Positive/negative trigger prompts, competitive routing cases, functional assertions, trace inspection and held-out tests.
- Anthropic skill creator: https://github.com/anthropics/skills/tree/main/skills/skill-creator
  - Practical examples of creating, evaluating and refining reusable skills.

## How to apply this research

1. Treat the open Agent Skills spec as the portability baseline.
2. Treat Codex/Claude-specific behavior as platform adapters, not universal requirements.
3. Prefer Sculta source/tests and observed workflow corrections over generic external advice.
4. Keep a record of when each source was checked; do not copy entire external documents into skills.
5. Revisit these links when frontmatter constraints, runtime loading or evaluation tooling changes.
