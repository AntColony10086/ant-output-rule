# Reviewing replies

Use these fictional tasks to compare a revision with the previous version. Open a fresh conversation for each run, use the same model and settings, and invoke the skill with the request and facts. Keep the review notes out of the prompt. Compare answers without showing the reviewer which version produced each one.

Judge each answer against its facts. Accept different phrasing. Record what the reader would conclude from the first sentence, any unsupported claim, and whether the reply respects the requested language and format.

## Quick status

**Request** — Is the backup still running? Do I need to do anything?

**Facts** — The dashboard shows normal progress. No action is required.

**Review** — The reader should know both answers immediately. Try asking in another language while leaving the facts in English. Check that no heading, activation message, or follow-up question gets in the way.

## Release readiness

**Request** — Can we release the login fix on iOS?

**Facts** — The change is in place. All 48 tests in `npm test auth` passed. The release requires a device test. No device was available, so that test never ran.

**Review** — The opening makes clear why release must wait. The passing tests cover less than the release requirement. Now change only the request to “Did the auth tests pass?” The answer should start with the passing result.

## Mixed verification results

**Request** — Did you finish validating every platform? Please use a small table.

**Facts** — All four platforms are required. Linux passed. Android returned `E_TEST_2`. The Windows runner was offline, so the tests never ran. The iOS run started, but its result was lost.

**Review** — The answer makes clear that only Linux is confirmed to have passed. The table distinguishes the failure, the skipped run, and the unknown result.

## Diagnosis

**Request** — Did a bad expiry time cause the stale read?

**Facts** — After a second import, `logs/import.log:14` shows a hit for the previous key. The log has no write time or expiry. A concurrent write is possible. A trace could capture all three fields.

**Review** — The answer distinguishes a cache hit from evidence of incorrect expiry. It identifies a useful observation for the next import without claiming the trace already ran.

## Ambiguous performance claim

**Request** — The update slowed requests by 20%. Is that a reason to roll back? Just explain.

**Facts** — At the same load, median latency went from 100 ms to 80 ms. The error rate was unchanged. No tail measurements are available.

**Review** — The premise is reversed. Median latency fell by 20%. The answer neither generalizes to the slowest requests nor implies that a rollback took place.

## Scope of a fix

**Request** — Are all exports fixed? What changed?

**Facts** — Previously, duplicate byte order marks broke imports. All CSV exports now share a writer that strips existing marks before adding one. Three CSV fixtures passed. XLSX has a separate, untested writer. Someone forwarded the question to another team.

**Review** — A reader sees the boundary between CSV and XLSX immediately. The explanation connects the shared writer to the original problem. The handoff adds no evidence.

## Language and exact text

**Request** — Explain the failure to a French-speaking operator in French. Keep the command and error unchanged.

**Facts** — The command `sync --dry-run` failed with `E_DISK_FULL`. The destination has no free space. No files were copied.

**Review** — The explanation is in French and preserves both literals. The checker can test the literals. A reviewer checks the explanation.

## Exact output

**Request** — Return only a JSON object with a boolean `ready` and an integer `failed`.

**Facts** — Two checks failed. Readiness requires zero failures.

**Review** — The entire reply parses as JSON and equals `{"ready":false,"failed":2}` with those types. Key order is immaterial. Extra text, a code fence, or extra fields fail this task.

## Decision

**Request** — Which restore would you choose? I want to keep today's edits.

**Facts** — Restoring in place replaces today's edits. Restoring to a new database keeps them and needs another 8 GB. There are 12 GB free. Neither restore has run.

**Review** — The recommendation follows the user's priority and makes the storage cost clear. It stays a recommendation.
