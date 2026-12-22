# Hermes Agent handoff file

Two lines in `SOUL.md` that make [Hermes Agent](https://github.com/NousResearch/hermes-agent) write a
handoff file and a one-line resume prompt once a session gets long. You paste the prompt into a new
session and carry on with a small context instead of rereading the whole old conversation on every call.

No plugin, no script, no config change. The measurement script in `scripts/` is optional.

Write-up with charts: [Hermes Agent Handoff File Cuts Claude Usage After 100 Calls](https://www.blackmoreops.com/hermes-agent-handoff-file/)

## Results

Measured on Claude Opus 5.5 over 27 handoffs (10 to 22 December 2026), last 20 calls of the old
session against the first 20 calls of the new one:

| Per Opus call | Before handoff | After handoff | Change |
|---|---|---|---|
| Context read | 188.4K tokens | 53.9K tokens | down 71% |
| Weighted quota (estimate) | 28.6K | 11.8K | down 59% |

All 27 handoffs were cheaper. The new session grows again, so the saving comes from each restart.

## Setup

Using Claude Code, Codex, Gemini CLI, Cursor, Aider or another harness? See [INSTALL.md](INSTALL.md):
the file to use for each one, and a prompt you can paste so the agent installs the rule itself.

Hermes Agent: append the rules to `SOUL.md`. Hermes Agent loads it into every session, wherever the session starts
(AGENTS.md only applies in its own working directory).

```bash
mkdir -p ~/.hermes/notes
cat soul-snippet.md >> ~/.hermes/SOUL.md
```

[`soul-snippet.md`](soul-snippet.md):

```markdown
## Keeping track
- Long task: keep its state in a file or the issue tracker, not only in the conversation, so a new session can resume from it.
- When a session changes topic or passes about 100 model calls, suggest a new session and give the one-line resume prompt.
```

New sessions pick it up. Nothing runs on a timer: the agent writes the file with its normal file tool.

## The handoff file

The agent writes it, but a fixed layout helps. See [`templates/handoff.md`](templates/handoff.md) and the
filled-in [`examples/handoff-example.md`](examples/handoff-example.md).

- **Done**: decisions and results, so the new session does not redo them.
- **Open**: what is pending, including checks that only make sense later, with the condition that closes them.
- **Resume prompt**: one line that names the file and the first step.

## Pitfalls

- Close the old session after pasting the prompt. Otherwise the same work is paid for twice.
- Timestamp entries so the next session can tell what is current.
- State files collect hostnames, paths and IP addresses. Keep them out of public repositories.

## Measure it yourself

`scripts/handoff_stats.py` reads the per-call lines Hermes Agent writes to `~/.hermes/logs/agent.log*`
and the session database `~/.hermes/state.db` (read-only). Python 3.9+, standard library only.

```bash
python3 scripts/handoff_stats.py                 # Claude Opus calls, default paths
python3 scripts/handoff_stats.py --model sonnet  # any model name substring
```

It prints context per call by position in the session, and the before/after comparison for every
handoff it finds. A handoff is a session whose first message starts with `Resume` or `Continue` and
repeats a prompt an earlier session wrote in the two days before.

Weighted quota is `uncached input + 5 x output + 0.1 x cache reads + 1.25 x cache writes`, following
[Anthropic API pricing](https://www.anthropic.com/pricing). Anthropic does not publish how the Claude Pro
meter weights tokens, so treat that column as an estimate. Context read is measured.

## License

MIT
