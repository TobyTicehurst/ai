# ai

Personal Claude Code setup: writing rules, documentation skills and read-aloud. One repository serves every account and machine.

## Contents

| Path | What it does |
|---|---|
| `global/CLAUDE.md` | Rules loaded into every session: reply format, visuals, unbiased judgement, no prompt leakage |
| `skills/document/` | `/document`: document code for human readers and report what was left out |
| `skills/ste/` | `/ste`: write in Simplified Technical English, with the project glossary as its technical names |
| `skills/document/vale/` | Vale styles: `Plain` for AI-style prose, `STE` for the checkable STE rules |
| `hooks/speak.py` | Read-aloud hook that speaks each finished reply with Piper |
| `install.py` | Installs all of the above into a Claude config folder |

## Install

Requires Python 3.9 or later. The commands are the same on Linux and Windows; use `python` instead of `python3` on Windows.

```bash
python3 install.py
```

| Option | Effect |
|---|---|
| `--config-dir DIR` | Install into another config folder, for a second account on the same machine |
| `--speak` | Add the read-aloud hook |

The installer adds one import line to the config folder's `CLAUDE.md`, so rules that belong to a single account or machine can sit beside it in that file.

After `git pull`:

- Linux: nothing to do. The rules are imported and the skills are links.
- Windows: run `install.py` again if skills changed. Skills are copied unless Developer Mode allows links.

## Read-aloud

1. Install Piper:

   ```bash
   pip install piper-tts
   ```

2. Download a voice into `~/.claude-speak/voices`. Samples are at <https://rhasspy.github.io/piper-samples>.

   ```bash
   python3 -m piper.download_voices en_GB-alan-medium --data-dir ~/.claude-speak/voices
   ```

3. Add the hook and check that it speaks:

   ```bash
   python3 install.py --speak
   python3 hooks/speak.py test
   ```

4. Turn it on. It stays off until you do.

   ```bash
   python3 hooks/speak.py on
   ```

| Command | Effect |
|---|---|
| `speak.py on` / `off` | Turn read-aloud on or off for every session |
| `speak.py stop` | Stop the reply being spoken now |
| `speak.py status` | Show the state, the voice and the Piper command found |
| `speak.py --dry-run < hook.json` | Print the text that would be spoken |

| Variable | Default | Meaning |
|---|---|---|
| `CLAUDE_SPEAK_VOICE` | `en_GB-alan-medium` | Piper voice |
| `CLAUDE_SPEAK_MAX_CHARS` | `1200` | Longest text spoken from one reply |
| `CLAUDE_SPEAK_PIPER` | found automatically | Command that runs Piper |

Things that will surprise you:

- Code blocks and tables are not spoken. The hook says "Code omitted" or "Table omitted".
- A new reply cuts off the one still being spoken.
- If Piper is installed in a different Python from the one that runs the hook, set `CLAUDE_SPEAK_PIPER`, for example to `/path/to/venv/bin/python -m piper`.
- Some Piper releases name the module `piper_tts`. The hook tries both; use the matching name in step 2.

## Vale

| Style | Checks | Config |
|---|---|---|
| `Plain` | AI-style phrases and words, intensifiers, closing maxims, "not X but Y", em-dashes, sentences about the writing, sentences over 25 words | `skills/document/vale/.vale.ini` |
| `STE` | Passive voice, perfect tenses, -ing forms, modals, contractions, wordy terms, steps over 20 words, paragraphs over six sentences, noun clusters | `skills/document/vale/ste.ini` (with `Plain`) |

```bash
vale --config skills/document/vale/.vale.ini FILE.md
```

To use `Plain` in every repository, point `StylesPath` in your user-wide `.vale.ini` at `skills/document/vale/styles`.

## Simplified Technical English

`/ste` applies the writing rules of ASD-STE100. It does not contain the standard's dictionary. The specification is free from <https://www.asd-ste100.org>.

Each project supplies its technical names in `GLOSSARY.md`, in the root or in `docs/`:

```markdown
## Commonly used

chunk (noun) - A 32 × 32 × 32 block of voxels
remesh (verb) - Build the mesh of a chunk again

## Acronyms

LOD - Level of detail
```

One term on each line. The headings are yours to choose, and the type in parentheses is optional.

The checker runs Vale with both styles and the glossary:

```bash
python3 skills/ste/check.py docs/guide.md
```

- A glossary term is never flagged, so an -ing word such as "meshing" passes once it is a term.
- Only the exact term is matched: "remesh" in the glossary does not cover "remeshing".
- The noun-cluster rule depends on Vale's part-of-speech tagger and misses some clusters.

## Changing the rules

- Delete a rule when a new model follows it unprompted.
- Add a rule when you correct the same thing twice. Phrase it as a default with a reason.
