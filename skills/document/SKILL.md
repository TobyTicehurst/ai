---
name: document
description: Document code for human readers, selecting what matters instead of listing everything. Use after writing or changing code, or when asked to document a module, a feature or a whole repository.
argument-hint: "[path or scope]"
---

Document the code named in the arguments. With no arguments, document the whole repository.

The reader is a software engineer who has never seen this code.

The steps below are a default process. Skip or reorder a step when the project clearly calls for it.

## 1. Find what exists

- Read the existing docs to learn what they cover and which terms they use. Do not copy their style or layout.
- Update a document that already covers the subject. Create a new one only when none fits.

## 2. Read the code and collect facts

- Read everything in scope before writing.
- Keep candidate facts in working notes, not in the document.

## 3. Select

Put each fact through one test: would the reader get stuck or do the wrong thing without it?

| Result | Where the fact goes |
|---|---|
| Yes, and most readers need it | Main text |
| Yes, but only for some tasks | Reference table or a linked page |
| No, or the code already says it plainly | Left out |

Facts that usually pass:

- What the thing is for and when not to use it.
- The mental model: the few concepts everything else hangs on.
- Why a design choice was made, when the reason is not visible in the code.
- Constraints, units, ordering and failure modes that would surprise a competent newcomer.
- The shortest path to a working result.

Facts that usually fail:

- Restated signatures, parameter lists and file listings.
- Every option, every edge case, every internal helper.
- History of how the code got here.

## 4. Write

Use this order:

1. What it is, in one or two sentences.
2. Quick start: the fewest steps to a working result.
3. How it works: the mental model, with a Mermaid diagram when there is structure or flow.
4. Common tasks, each as numbered steps.
5. Reference, limited to what a reader cannot find faster in the code.

- Put a constraint or failure mode beside the step it affects, not in a section of its own.
- Use one term for one thing, everywhere.
- Keep sentences short and active, one idea each.
- Use tables for parallel facts and prose for the reasons behind a design.

## 5. Check

- Confirm every command, path, name and default against the code. Run the examples when that is cheap.
- If `vale` is installed, run it on the files you wrote. Use the project's `.vale.ini` if there is one, otherwise `vale/.vale.ini` beside this file. Fix what it finds, unless a fix would make the sentence worse.
- Read the result as the reader. Cut anything that reader would skim past.

## 6. Report in chat

Keep this out of the documents.

- Files written or changed.
- Left out: one line per category of fact you dropped, so the user can ask for any of it back.
