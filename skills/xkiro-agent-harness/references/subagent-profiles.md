# xkcode subagent profiles (`~/.xkcode/agents/*.md`)

Markdown files that define launchable subagents — the xkcode analogue of Hermes specialist profiles.
Distinct from `~/.xkcode/AGENTS.md`, which is the single global instruction slot for the main session.

## Where they are discovered

| Scope | Path | Source tag |
|---|---|---|
| User (global) | `<storageRoot>/agents/` = `~/.xkcode/agents/` | `user` |
| Project | `<workingDirectory>/.xkcode/agents/` | `project` |
| Extra dirs | `<additionalDirectory>/.xkcode/agents/` | `project` |

A project-scoped profile may not override `permissionMode` (the parser drops it).

## File format

YAML frontmatter, then the body as the system prompt.

```markdown
---
name: engineering
description: Implementation, architecture, debugging, security and deployment.
color: blue
tools:
  - Bash
  - Read
  - Edit
  - Write
  - Glob
  - Grep
  - Skill
  - Search
model: deepseek/deepseek-v4.1-flash   # optional
thoughtLevel: high                     # optional
maxTurns: 40                           # optional
memory: project                         # optional: user | project | local
permissionMode: acceptEdits             # optional
injectAgentsMd: true                    # optional
skills:                                 # optional
  - superpowers
mcpServers:                             # optional: parent server NAMES only
  - supabase
---

System prompt body goes here. This is what the subagent is.
```

### Required fields

- `name` — **must equal the filename stem**. xkcode keys the agent by the frontmatter name, so
  `qa.md` with `name: QA` is a confusing agent at best; the validator enforces the equality.
- `description` — one line, non-empty. This is what the parent agent sees when choosing.

### Enum values (wrong value = silently dropped to the default)

- `color`: `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`
- `permissionMode`: `acceptEdits`, `auto`, `bypassPermissions`, `default`, `dontAsk`, `plan`
- `memory`: `user`, `project`, `local`

### Valid tool names

`Agent`, `Bash`, `DeferredToolCall`, `Edit`, `Glob`, `Grep`, `Read`, `SendMessage`, `Skill`,
`TaskOutput`, `TaskStop`, `TodoRead`, `TodoWrite`, `ToolSearch`, `WebFetch`, `WebSearch`, `Write`.

An unknown name is not an error in xkcode — that agent simply never has the tool. The validator
catches typos.

## The silent-drop trap

**A malformed profile is discarded with no error at launch time.** Bad frontmatter, a missing
`name`/`description`, or a `name` that disagrees with the filename means the agent just does not
appear in the launch list. Nothing fails; the parent agent never knows the role was supposed to
exist. Always validate before trusting a new or edited profile:

```bash
python3 ~/.hermes/scripts/check_xkcode_agents.py
# ok   qa  tools=10 color=yellow body=2405 chars
# 8 agents, 0 broken
```

The checker mirrors the parser's rules (frontmatter present and closed, name/description non-empty,
name equals stem, color in the enum, every tool name real, body non-empty). It is wired into
`ensure_agent_patches.py`, so it runs on the self-heal cron as well.

## Tool allowlists are how you enforce role independence

A "stay in your lane" paragraph is a suggestion; a tool allowlist is enforcement. Give each role
only the capabilities its contract requires:

- **QA** gets no `Edit`/`Write` on product code — it produces verdicts, not patches. Its
  independence is a capability property, not a promise.
- **Research** gets no `Bash` — it should not be mutating anything while gathering evidence.
- **Designer** keeps `Write`/`Edit` (it produces prototypes and style files) but not `Agent`.
- **Engineering** is the only role with a full write set.

## Shared block every profile should carry

Rather than repeating prose across files, append one common block covering:

1. **Never stop while work remains** — a request is a queue, not a turn; the four legitimate stops.
2. **Skills find-then-load** — call `skill_find(query=...)`, then `skill_read(name=...)`; never
   conclude no skill applies without a query.
3. **Stay in lane** — name when a request crosses into another role instead of absorbing it.
4. **Handoff shape** — what you did, evidence (commands run and real output), acceptance-criteria
   status, open risks, next owner.

Editing one file and forgetting the others is how the profiles drift apart. They are separate files,
so a change to the shared block is a multi-file edit — do all of them in one pass.

## Verifying it actually works

The launch list is not proof. Prove one runs:

```bash
# list (cheap — reads the agent registry)
node /opt/xKCode/resources/glm/zcode.cjs -p "List ONLY the subagent names from my own agent
files, not built-in, not plugin. Names only." --cwd /tmp --mode yolo --no-color

# run one for real — expect a returned agent id in the parent's answer
node /opt/xKCode/resources/glm/zcode.cjs -p "Launch the qa subagent and ask it to state its
three evidence rules in its own words. Then say which agent you used." --cwd /tmp --mode yolo --no-color
```

A successful launch returns an id like `agent_52c2ffbb-d527-47f6-b46c-b63443eaf8a0`. No id means it
never started.

## Porting from Hermes specialist profiles

When mirroring `~/.hermes/profiles/*/SOUL.md` into xkcode agents:

- **Strip the Hermes-only machinery**: `~/.hermes/team/CHARTER.md` reads, kanban handoffs,
  `delegate_task`, `omh_*` tooling. xkcode has none of it, and a prompt that instructs it produces
  a confused agent.
- **Keep the domain substance**: what the role owns, its rules, its handoff output shape.
- **Map the rules into tool allowlists** rather than leaving them as prose (see above).
- **Not every profile is an agent.** Teaching/tutor modes, persona/script-writing briefs, and
  stack-preference profiles are session modes for the main agent, not delegable roles. Porting them
  as subagents creates roles nobody launches.
