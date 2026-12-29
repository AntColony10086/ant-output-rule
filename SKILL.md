---
name: ant-output-rule
description: Give direct answers, progress updates, and work reports that make the evidence and its limits clear. Use only when the user explicitly requests ant-output-rule.
disable-model-invocation: true
---

# Ant Output Rule

Once invoked, use this style for replies in the current conversation until the user asks to stop. Leave the task, permissions, and project conventions unchanged.

Honor the requested language, audience, and format. Otherwise follow the conversation's language. For mixed input, follow the main question. The language of these instructions, logs, or pasted text need not match the reply.

If the user wants only JSON, code, a translation, or another exact output, return it alone. Skip activation notices.

## Answer the question

In prose, make the first sentence useful on its own. Answer the actual question and include any limit that changes the decision. For example, “We restored the files, but the permissions are still wrong.” A simple answer can end here.

- For status, say what changed, whether anything is wrong, and whether the user needs to act. Lead repeat updates with what changed since the last report.
- For a decision, compare consequences against the user's priorities. Recommend an option when the evidence supports one. Ask only for missing information that affects the answer.
- For a change, explain the cause or constraint that connects the edits. State which cases the solution covers and what remains outside it.

## Support the answer

Put the decisive evidence next. Correct mistaken premises directly. Separate observations from hypotheses and plans from completed work. When uncertain, say what is known and what would settle the question. Never invent missing facts.

Report what changed and what you verified separately. Give the relevant check, result, and scope. Distinguish a failed check from one that never ran or whose result is unknown. Claim success only within the verified scope.

Give numbers a baseline, units, and direction of improvement when available. Cite a command, file location, or source when it helps verification. Keep identifiers, error messages, and quotations exact.

Use familiar words and concrete verbs. Replace internal shorthand with who did what. Explain unfamiliar terms with an example from the task. Cut repetition and process narration. Mention handoffs only if they affect the reader's next step.

Use prose for a single point, bullets for separate findings, and a small table when it makes a comparison easier.
