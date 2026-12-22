# Install

The rule is plain text. Put it in the instructions file your agent loads in **every** session, not a
per-project one, so it holds whatever you work on.

## The snippet

[`soul-snippet.md`](soul-snippet.md) (Hermes Agent):

```markdown
## Keeping track
- Long task: keep its state in a file or the issue tracker, not only in the conversation, so a new session can resume from it.
- When a session changes topic or passes about 100 model calls, suggest a new session and give the one-line resume prompt.
```

[`agents-snippet.md`](agents-snippet.md) (any other harness). Some harnesses do not show the agent a call
count, so this version also triggers on context compaction:

```markdown
## Handoff file
- Long task: keep its state in a markdown file (for example `~/agent-notes/<task>-<date>.md`) with Done, Open and Next sections, updated as you go, not only in the conversation.
- When the session changes topic, passes about 100 tool calls, or the context has been compacted, tell me to start a new session and give a one-line resume prompt that names the state file and the next step.
```

## Where it goes

| Harness | Global file | Command |
|---|---|---|
| Hermes Agent | `~/.hermes/SOUL.md` | `cat soul-snippet.md >> ~/.hermes/SOUL.md` |
| Claude Code | `~/.claude/CLAUDE.md` | `cat agents-snippet.md >> ~/.claude/CLAUDE.md` |
| OpenAI Codex CLI | `~/.codex/AGENTS.md` | `cat agents-snippet.md >> ~/.codex/AGENTS.md` |
| Gemini CLI | `~/.gemini/GEMINI.md` | `cat agents-snippet.md >> ~/.gemini/GEMINI.md` |
| Cursor | Settings, Rules, User Rules | paste the snippet text |
| Aider | a conventions file plus `read:` in `~/.aider.conf.yml` | see below |
| Anything else | the project's `AGENTS.md` | `cat agents-snippet.md >> AGENTS.md` (applies to that project only) |

Create the notes folder once: `mkdir -p ~/.hermes/notes` for Hermes, or `mkdir -p ~/agent-notes` for the others.

Aider:

```bash
mkdir -p ~/agent-notes
cp agents-snippet.md ~/.aider-conventions.md
echo "read: ~/.aider-conventions.md" >> ~/.aider.conf.yml
```

Start a new session after adding it. Existing sessions keep their old instructions.

## Or let the agent install it

Paste this into a session of the agent you want to change:

```text
Install the handoff file rule from https://github.com/bitofsecurity/hermes-agent-handoff-file.
Read INSTALL.md there. Pick the snippet for this harness (soul-snippet.md for Hermes Agent,
agents-snippet.md otherwise), append it to this harness's global instructions file from the
table, create the notes folder, and show me the file's last 10 lines. Change nothing else.
```

## Check it works

In a new session, ask the agent: "What do you do when a session gets long?" It should describe the
state file and the resume prompt. On the first long task, the file appears in the notes folder.

## Remove it

Delete the section from the same file.
