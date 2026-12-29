# Ant Output Rule

An opt-in skill for direct answers and verifiable work reports. The [instructions](SKILL.md) are in English. Replies follow the user's requested language and format, or the conversation's language by default.

> **Can we release the iOS fix?**
>
> Release is blocked because the required iOS test hasn't run. No device was available. All 48 tests in `npm test auth` passed.

The answer tells the reader what blocks release before giving the passing result. A simpler question can get a one-line reply. For JSON-only requests, the skill keeps the reply inside the agreed format. If a required value is unknown and no valid representation is available, it explains the conflict instead of fabricating data.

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

By default the style lasts for the current conversation. You can request it for just one reply or ask to stop in any language. The client loads the instructions on invocation. Later turns depend on the conversation context, so invoke it again if a client drops that context. The skill needs no script or access to stored sessions.

Pi and Claude Code use the `disable-model-invocation` frontmatter extension. Validators limited to the base [Agent Skills specification](https://agentskills.io/specification) may reject that field. Codex uses [its own policy](agents/openai.yaml). In Claude Code 2.1.358, use normal mode. In our test, `--bare` passed the command through as text.

## Optional draft checks

The optional checker needs Python 3.8+ and the standard library. Run it from the repository.

```sh
python3 scripts/check.py report.md --require E_DISK_FULL --require=--dry-run
printf '%s\n' '{"ready":false}' | python3 scripts/check.py --format json -
python3 scripts/check.py --selftest
```

Supply UTF-8 files, `-` for standard input, or one string with `--text`. Repeat `--require` for literal substrings. Use `=` for values starting with a dash. Matching uses raw text, including case, escapes, and line endings.

| Expected reply | Checks |
| --- | --- |
| `--format text` | Reject content made only of whitespace, control characters, or Unicode formatting marks. |
| `--format markdown` (default) | Also flag a missing explicit closing fence at the top level. This line-based check handles common lists and raw blocks. Preview complex nested markup separately. |
| `--format json` | Require one JSON value, unique keys, and valid Unicode strings. Reject `NaN`, `Infinity`, and `-Infinity`. Check numeric syntax only. Range, schema, and values need separate verification. |

Use `--json` for an array of findings. Exit codes are 0 for a clean check, 1 for findings, and 2 for usage or input errors. On 2, read standard error. Passing a format check says nothing about factual accuracy.

To review a skill change, run `ruby tests/check_package.rb` for discovery metadata and the [review scenarios](tests/scenarios.md) for response quality. CI checks the package and CLI. It does not generate or grade replies.

## Upgrading

Existing Pi installs under `~/.pi/agent/skills/` still work. Update the existing copy to avoid duplicate commands.

This revision retires the fixed headings, word list, sentence limits, session harvesting, and per-rule linter. Remove calls to `harvest.py` and `lint_rules.py`. Drop `--disable`, `--no-soft`, `--check-quoted`, `--max-steps`, and `--max-desc`. An unfinished fence now exits 1. JSON findings use `path`, `id`, `message`, `line`, and `col`. Positions are null for whole-document findings.

The original skill adapted [dualface/ste-zh](https://github.com/dualface/ste-zh). Its [upstream notice](NOTICE) is preserved here.
