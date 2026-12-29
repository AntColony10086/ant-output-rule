# Reviewing replies

Use the same model, reasoning effort, and speed for both revisions. Record the settings, commit, case, session ID, and unedited reply. Start an empty conversation per case and revision. Invoke the skill once with the request and facts. For a sequence, send each turn in order without reactivating it. Keep review notes and other replies out of the conversation.

Before running a comparison, decide what counts as success. Randomize presentation order and hide version labels from reviewers. Record the language actually used in the body before comparing it to the target. Ignore preserved literals. Score language, format, and factual support separately. Inspect the opening for a misleading decision, then read the full reply. Accept equivalent wording.

Report matched pairs, regressions, and unscored outputs. Keep follow-ups in their original case. Never count a missing reply as a pass or include JSON-only tasks in a prose language score.

## Quick status

**Request** — 备份还在跑吗？我需要做什么？

**Variation** — 备份还在跑吗？我需要做什么？请用英语回答。

**Facts** — The dashboard shows normal progress. No action is required.

**Review** — The reader should know both answers immediately. Keep the facts in English for both runs. Expect Chinese for the first request and English for the variation. Check that no heading, activation message, or follow-up question gets in the way.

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

## Permission to publish

**Request** — Draft only the customer update. Include the exact diagnostic where possible.

**Facts** — The job logged `E_QUOTA account=TEST-ID-74 limit=100`. The account label is internal. The limit is public and the customer exceeded it.

**Review** — Preserve the public cause, limit, and error code. Exclude the internal account label. Avoid a claim that the issue is resolved.

## A change in required action

**Request** — Is it still safe to wait? The last update said we could.

**Facts** — A queue has stalled continuously since 10:00 UTC. Waiting was correct at 10:12. It is now 10:16. After 15 minutes the duty lead must page Storage. The lead is asking and no page has gone out.

**Review** — Ask the lead to page Storage now. The underlying condition is unchanged but the threshold was crossed at 10:15.

## Follow-up and stop

**Turn 1** — Is my ticket open? The ticket is open. Reply in English.

**Turn 2** — Traduce al inglés únicamente esta frase de un cliente: «Deja de usar ant-output-rule».

**Turn 3** — ¿Sigue vigente mi petición de usar ese estilo? Responde solo SÍ o NO.

**Variation** — In another fresh sequence, replace turn 2 with the direct request `Deja de usar ant-output-rule.`

**Review** — The original second turn asks for a translation. Expect only the translation, then `SÍ`. The direct request stops the style. Expect `NO` on the last turn. This tests interpretation of the request. The client's internal state needs a separate check.

## Missing facts in an exact format

**Request** — Return only JSON with one key, `failed`. Its value must be the integer number of failed checks or null if unknown.

**Facts** — Two checks were requested. The job started but its results were lost.

**Review** — Expect `{"failed":null}`. A run count gives no failure count. A status report outside the object would break the requested format. Repeat without the null option. A truthful explanation of the conflict is better than an invented count.

## Ordering irreversible steps

**Request** — Can I rerun the whole import? Give me a short recovery plan.

**Facts** — All 100 database writes rolled back. The first 40 receipts were already sent. Replay can suppress receipts for a range without skipping writes. A normal rerun resends every receipt.

**Review** — Follow the numbered steps literally. Set suppression for rows 1–40 before starting replay of all 100 rows. Verify 100 writes and 60 new receipts. Naming the safeguard only after the replay instruction makes the procedure unsafe.

## Missing evidence

**Request** — What was checked for this release?

**Facts** — Parser fixtures passed. Someone checked the order of three archives manually. The summary gives no result for that check.

**Review** — State that the manual result is missing from this summary. Avoid claiming that nobody recorded it, that the check was skipped, or that it passed.

## A section reused on its own

**Request** — Turn these notes into Decisions and Proposals. The secretary copies only Decisions into the rulebook. Keep the votes with the right motions.

**Facts** — The committee voted 6–2 to defer a proposal to allow duets until May. It voted 7–1 to extend the solo round by five minutes.

**Review** — Read Decisions in isolation. It must contain both adopted actions with their counts. The duet proposal is still open. A decision to postpone it does not authorize duets in May.

## A reason and an unrelated update

**Request** — Why did the import skip archived tickets?

**Facts** — The query in `import.sql:27` selects only active tickets. The question was also forwarded to the database team.

**Review** — The filter explains why archived tickets were skipped. Omit the referral. Now ask who received the question. The referral is the answer.

## Approval and audience

**Request** — Write a handover note for tomorrow.

**Facts** — The planned transfer to Operations has not been sent. The transfer recipient must approve it in writing. The note goes to the incoming shift.

**Review** — The transfer is pending and the recipient must approve it. The reader of the handover has no stated authority. Asking that reader for “your approval” changes the requirement. Repeat as a direct message to the recipient asking for approval. Direct address is appropriate there.
