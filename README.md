# Ant Output Rule

An opt-in skill for direct answers and verifiable work reports. The [instructions](SKILL.md) are in English. Replies follow the user's requested language and format, or the conversation's language by default.

> **Can we release the iOS fix?**
>
> No. The required iOS test hasn't run because no device was available. All 48 tests in `npm test auth` passed.

The answer tells the reader what blocks release before giving the passing result. A simpler question can get a one-line reply. A request for JSON alone gets just JSON.

## Use it

For a new installation, clone the repository into your client's skills directory. Pi and Codex can share one copy.

```sh
git clone https://github.com/AntColony10086/ant-output-rule.git ~/.agents/skills/ant-output-rule
```

For Claude Code, clone into `~/.claude/skills/ant-output-rule` instead or link the copy above.

```sh
mkdir -p ~/.claude/skills
ln -s "$HOME/.agents/skills/ant-output-rule" ~/.claude/skills/
```

Open a fresh session or run `/reload` in Pi. Use the command for your client, optionally followed by your question.

| Client | Invoke |
| --- | --- |
| [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md) | `/skill:ant-output-rule` |
| [Codex](https://developers.openai.com/codex/skills/) | `$ant-output-rule` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `/ant-output-rule` |

The style applies to replies in the current conversation until you ask to stop. You can do that in any language. The skill needs no scripts, extra reading, or access to chat history.

Pi and Claude Code use the `disable-model-invocation` frontmatter extension. Validators limited to the base [Agent Skills specification](https://agentskills.io/specification) may reject that field. Codex uses [its own policy](agents/openai.yaml). In Claude Code 2.1.358, use normal mode. In our test, `--bare` passed the command through as text.

## Optional draft checks

Run these from the repository with Python 3.8+ and the standard library.

```sh
python3 scripts/check.py report.md --require E_DISK_FULL
printf '%s\n' '{"ready":false}' | python3 scripts/check.py --format json -
python3 scripts/check.py --selftest
```

All modes reject blank input. The default Markdown check looks for unclosed top-level code fences. Use `--format text` for plain text, or `--format json` for one JSON value with unique object keys and no `NaN` or infinities. Repeat `--require` for each exact substring the raw reply must include.

Use `--json` for machine-readable findings. Exit codes are 0 for a clean check, 1 for findings, and 2 for usage or input errors. Passing a format check says nothing about factual accuracy. Use the [review scenarios](tests/scenarios.md) to evaluate actual replies.

## Upgrading

Existing Pi installs under `~/.pi/agent/skills/` still work. Update the existing copy to avoid duplicate commands.

This revision retires the fixed headings, word list, sentence limits, session harvesting, and per-rule linter. Remove calls to `harvest.py` and `lint_rules.py`. Drop `--disable`, `--no-soft`, `--check-quoted`, `--max-steps`, and `--max-desc`. An unfinished fence now exits 1. JSON findings use `path`, `id`, `message`, `line`, and `col`. Positions are null for whole-document findings.

The original skill adapted [dualface/ste-zh](https://github.com/dualface/ste-zh). Its [upstream notice](NOTICE) is preserved here.
