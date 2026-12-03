---
name: ste
description: Write or rewrite technical documentation in Simplified Technical English (ASD-STE100 style), using the project's glossary for technical names. Use when asked for STE, Simplified Technical English, controlled language, or text for readers whose first language is not English.
argument-hint: "[file or text to write or rewrite]"
---

Write or rewrite the text named in the arguments with the rules below.

These rules follow the writing rules of ASD-STE100. The standard's dictionary is not included here, because ASD holds the copyright. Where the user gives you the specification, the specification wins. Where a rule would make a sentence less clear or less correct, break the rule.

## 1. Find the glossary

- Look for `GLOSSARY.md` or `glossary.md` in the project root, then in `docs/`.
- The glossary gives the technical names and technical verbs of the project. These words are approved, with the meaning the glossary gives.

Glossary format: one term on each line, in sections under any headings.

```markdown
## Commonly Used

- Chunk (noun) - A 32 × 32 × 32 block of voxels
- Remesh (verb) - Build the mesh of a chunk again

## Acronyms

- LOD - Level of detail
```

## 2. Words

- Use one word for one meaning, and one meaning for one word. Do not change a word for variety.
- Use a glossary term each time you refer to that thing. Do not use a different word for it.
- Use a technical name as a noun or an adjective only. Do not use it as a verb.
- Identifiers, commands, file names and labels on a screen are technical names. Write them exactly, in code font.
- Choose the short, common word: "use", "do", "start", "stop", "before", "show", "help".
- Use "can" for ability, "must" for obligation and "will" for the future. Do not use "may", "might", "should" or "shall".
- Write words in full. Do not use contractions.
- Use an article ("the", "a", "an") or "this" before a noun where English needs one. Do not drop words to make a sentence shorter.
- Put three nouns at most in a row. Add a preposition or a hyphen to break a longer group.
- Use British spelling ("colour", "initialise", "centre"). Do not change the spelling of identifiers.

## 3. Verbs

- Use these forms only: the infinitive, the imperative, the simple present, the simple past and the future with "will".
- Do not use perfect tenses ("has changed") or progressive tenses ("is changing").
- Do not use the -ing form of a verb, unless it is part of a technical name.
- Use the past participle only as an adjective ("the compiled file").
- Use the active voice in instructions. Use it in descriptions where you know who or what does the action.
- Use a verb for an action, not a noun: "install the package", not "do the installation of the package".

## 4. Instructions

- Write one instruction in each sentence. Join two only when the actions occur at the same time.
- Use the imperative: "Run the tests."
- Use 20 words at most.
- If an instruction has a condition, put the condition first: "If the build fails, delete the cache."
- Number the steps of a procedure.

## 5. Descriptions

- Use 25 words at most in a sentence.
- Give one topic to each paragraph, and start the paragraph with that topic.
- Use six sentences at most in a paragraph.
- Give new information a little at a time. Use a list when a sentence has three or more parallel items.
- Use connecting words ("thus", "then", "but", "and") to show how sentences relate.

## 6. Warnings and notes

- Start a warning or a caution with a clear command, then give the risk: "Do not edit `schema.sql` by hand. The next migration will overwrite it."
- If a condition applies, put it first.
- A note gives information. Do not put an instruction in a note.

## 7. Counting words

- A number, a code identifier or a hyphenated group counts as one word.
- Text in parentheses counts as a separate sentence.

## 8. Check

1. Run the checker beside this file on each file you wrote:

   ```bash
   python3 check.py FILE...
   ```

   It runs Vale with the STE rules and the glossary. It needs Vale to be installed.
2. Fix each error. Fix each suggestion, unless the fix makes the sentence worse.
3. The checker cannot see meaning. Read the text again for: one topic in each sentence, the condition first, and one word for one thing.

## 9. Report in chat

- The files you changed.
- Words you needed that are not in the glossary. Suggest a glossary row for each.
- Rules you broke on purpose, with the sentence and the reason.
