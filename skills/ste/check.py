#!/usr/bin/env python3
"""Check Markdown files against the STE rules and the project glossary.

  python3 check.py FILE...                 # glossary found automatically
  python3 check.py --glossary PATH FILE...
  python3 check.py --show-terms FILE...    # print what was read from the glossary

Runs Vale with the Plain and STE styles from ../document/vale. The terms in the
glossary are accepted as technical names. A glossary has one term on each line,
as `term (type) - meaning`, under any headings.
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLES = HERE.parent / "document" / "vale" / "styles"
NAMES = ("GLOSSARY.md", "glossary.md", "docs/glossary.md", "docs/GLOSSARY.md",
         "doc/glossary.md", "documentation/glossary.md")


def find_glossary(start):
    for folder in [start, *start.parents]:
        for name in NAMES:
            if (folder / name).is_file():
                return folder / name
        if (folder / ".git").exists():
            break
    return None


ENTRY = re.compile(r"\s*(?:[-*]\s+)?(.+?)(?:\s+\(([^)]+)\))?\s+[-\u2013\u2014]\s+\S")


def read_glossary(path):
    """Return the terms: one per line, as `term (type) - meaning`. Headings are ignored."""
    terms, fenced = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or line.lstrip().startswith("#"):
            continue
        match = ENTRY.match(line)
        if match:
            terms.append(re.sub(r"[`*_]", "", match.group(1)).strip())
    return terms


def build_config(tmp, terms):
    shutil.copytree(STYLES, tmp / "styles")
    styles = "Plain, STE"
    lines = ["StylesPath = styles", "MinAlertLevel = suggestion"]
    if terms:
        vocab = tmp / "styles" / "config" / "vocabularies" / "Project"
        vocab.mkdir(parents=True)
        (vocab / "accept.txt").write_text(
            "\n".join("(?i)" + re.escape(t) for t in terms) + "\n", encoding="utf-8")
        lines.append("Vocab = Project")
    lines += ["", "[*.md]", f"BasedOnStyles = {styles}"]
    config = tmp / ".vale.ini"
    config.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--glossary", type=Path)
    parser.add_argument("--show-terms", action="store_true")
    args = parser.parse_args()

    if not shutil.which("vale"):
        sys.exit("check: Vale is not installed. See https://vale.sh/docs/install")

    glossary = args.glossary or find_glossary(args.files[0].resolve().parent)
    terms = read_glossary(glossary) if glossary else []
    print(f"Glossary: {glossary or 'none found'} ({len(terms)} terms)", flush=True)
    if args.show_terms:
        for term in terms:
            print(f"  term   {term}")
        sys.stdout.flush()

    with tempfile.TemporaryDirectory() as tmp:
        config = build_config(Path(tmp), terms)
        result = subprocess.run(
            ["vale", "--config", str(config), *[str(f.resolve()) for f in args.files]],
            check=False)
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
