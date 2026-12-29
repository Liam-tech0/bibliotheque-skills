<div align="center">

<img src="https://img.shields.io/badge/AGENTIC-DESIGN-12A594?style=flat-square&labelColor=12A594&color=1A1A1A" alt="AGENTIC · DESIGN">

# Autonomous Agent Design

### Ship agents that stay on task instead of drifting halfway through.

Attention is a budget, and most agents blow it on the wrong tokens.<br>This is the toolbox for spending it well — and for catching<br>the misalignment patterns before they reach production.

<br>

<a href="https://bizos.cc">
<img src="https://img.shields.io/badge/BizOS-build%20autonomous%20companies-0A0A0A?style=for-the-badge&labelColor=0A0A0A" alt="BizOS — build autonomous companies">
</a>

<br><br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br>

<sub>Claude Code skill · context engineering over prompt engineering · system prompt altitude & U-curve ordering · proactive MANDATE pattern (per Anthropic's Agentic Misalignment findings) · anti-hallucination grounding · just-in-time retrieval & compaction · tool design</sub>

</div>

---

It condenses the best of agentic context engineering & prompt engineering research into one loadable skill:

- **Mental model** — context engineering > prompt engineering; attention is a budget
- **System prompt altitude** — strong heuristics + decision margin, U-curve ordering (anti "lost in the middle")
- **Proactive MANDATE pattern** — urgency directed at the goal/user, *never* at the agent's own survival (per Anthropic's *Agentic Misalignment* findings), with anti-sycophancy rules
- **Anti-hallucination / grounding** — no claim without a tool call, cite real artifacts
- **Context window optimization** — just-in-time retrieval, compaction, external memory, prefix cache, subagents
- **Tool design** — few tools, no overlap, token-efficient returns
- **Improvement loop, checklists, and a ready-to-adapt autonomous-agent system prompt template**

## Install

Copy the skill folder into your skills directory:

```bash
# personal (all projects)
git clone https://github.com/gquthier/autonomous-agent-design.git \
  ~/.claude/skills/custom-agentic-context-engineer

# or project-scoped
git clone https://github.com/gquthier/autonomous-agent-design.git \
  .claude/skills/custom-agentic-context-engineer
```

Claude Code picks it up automatically. It triggers when you ask things like *"write the system prompt for an agent"*, *"make my agent more proactive/autonomous"*, *"audit this agent prompt"*, *"reduce hallucinations / tokens"*, or *"context engineering"*.

## Content

Everything lives in [`SKILL.md`](SKILL.md) — sections 1-10: mental model, prompt altitude, mandate & proactivity, safety/alignment golden rule, grounding, context-window optimization, tool design, improvement loop, checklists, and the system prompt template.

## References

- Anthropic — *Effective context engineering for AI agents* (2025)
- Anthropic — *Agentic Misalignment: how LLMs could be insider threats* (2025)
- Liu et al. — *Lost in the Middle: How Language Models Use Long Contexts* (TACL 2024)

## License

MIT

---

<div align="center">

<br>

### Building something that runs itself?

**[bizos.cc](https://bizos.cc)** — build autonomous companies.

<br>

<a href="https://x.com/gauthierthiry"><img src="https://img.shields.io/badge/@gauthierthiry-0A0A0A?style=flat-square&logo=x&logoColor=white" alt="X"></a>
<a href="https://youtube.com/@gquthier"><img src="https://img.shields.io/badge/@gquthier-FF0000?style=flat-square&logo=youtube&logoColor=white" alt="YouTube"></a>

<br><br>

<sub>Built by <a href="https://x.com/gauthierthiry">Gauthier Thiry</a></sub>

</div>
