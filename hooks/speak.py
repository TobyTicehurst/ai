#!/usr/bin/env python3
"""Read Claude's last reply aloud with Piper.

As a Stop hook:   reads the hook JSON on stdin and speaks the reply.
As a command:     speak.py on | off | status | stop | test
Check the text:   speak.py --dry-run < hook.json

State lives in ~/.claude-speak (shared by every Claude account on the machine).
Settings come from environment variables:

  CLAUDE_SPEAK_VOICE      Piper voice name        (default en_GB-alan-medium)
  CLAUDE_SPEAK_MAX_CHARS  Longest text to speak   (default 1200)
  CLAUDE_SPEAK_PIPER      Command that runs Piper (default: found automatically)
"""

import importlib.util
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

STATE = Path.home() / ".claude-speak"
ON_FLAG = STATE / "on"
PID_FILE = STATE / "pid"
VOICES = STATE / "voices"

VOICE = os.environ.get("CLAUDE_SPEAK_VOICE", "en_GB-alan-medium")
MAX_CHARS = int(os.environ.get("CLAUDE_SPEAK_MAX_CHARS", "1200"))
WINDOWS = os.name == "nt"


# ---------- text ----------

def last_reply(payload):
    """The final assistant text, from the hook payload or the transcript."""
    text = payload.get("last_assistant_message")
    if text:
        return text
    path = payload.get("transcript_path")
    if not path or not Path(path).is_file():
        return ""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") != "assistant":
            continue
        content = entry.get("message", {}).get("content", [])
        if isinstance(content, str):
            return content
        parts = [c.get("text", "") for c in content if c.get("type") == "text"]
        if "".join(parts).strip():
            return "\n".join(parts)
    return ""


def speakable(markdown):
    """Turn Markdown into text that sounds right when spoken."""
    text = re.sub(r"```.*?```", "\nCode omitted.\n", markdown, flags=re.S)
    out, in_table = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            if not in_table:
                out.append("Table omitted.")
            in_table = True
            continue
        in_table = False
        line = re.sub(r"^\s*#{1,6}\s*", "", line)            # headings
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)  # list markers
        line = re.sub(r"^\s*>\s?", "", line)                  # quotes
        line = line.strip()
        if not line or re.fullmatch(r"[-*_=\s]+", line):
            continue
        if line[-1] not in ".!?:;,":
            line += "."
        out.append(line)
    text = " ".join(out)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)    # links, images
    text = re.sub(r"https?://\S+", "link", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)                  # inline code
    text = re.sub(r"(\*\*|__|\*|~~)", "", text)               # emphasis
    text = re.sub(r"<[^>]+>", "", text)                       # html
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > MAX_CHARS:
        cut = text[:MAX_CHARS]
        end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
        text = (cut[: end + 1] if end > 0 else cut) + " The rest is on screen."
    return text


# ---------- audio ----------

def piper_command():
    override = os.environ.get("CLAUDE_SPEAK_PIPER")
    if override:
        return shlex.split(override, posix=not WINDOWS)
    exe = shutil.which("piper")
    if exe:
        return [exe]
    for module in ("piper", "piper_tts"):
        if importlib.util.find_spec(module):
            return [sys.executable, "-m", module]
    return None


def play(wav):
    if WINDOWS:
        import winsound
        winsound.PlaySound(str(wav), winsound.SND_FILENAME)
        return
    players = (["afplay"], ["pw-play"], ["paplay"], ["aplay", "-q"])
    for player in players:
        if shutil.which(player[0]):
            subprocess.run(player + [str(wav)], check=False)
            return
    sys.exit("speak: no audio player found (tried afplay, pw-play, paplay, aplay)")


def stop_previous():
    try:
        pid = int(PID_FILE.read_text())
    except (OSError, ValueError):
        return
    if pid == os.getpid():
        return
    try:
        if WINDOWS:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           capture_output=True, check=False)
        else:
            try:
                os.killpg(pid, signal.SIGTERM)
            except ProcessLookupError:
                os.kill(pid, signal.SIGTERM)
    except OSError:
        pass
    PID_FILE.unlink(missing_ok=True)


def say(text):
    piper = piper_command()
    if not piper:
        sys.exit("speak: Piper not found. Install it with: pip install piper-tts")
    STATE.mkdir(exist_ok=True)
    VOICES.mkdir(exist_ok=True)
    stop_previous()
    if not WINDOWS:
        try:
            os.setsid()  # own process group, so the next run can stop us and the player
        except OSError:
            pass
    PID_FILE.write_text(str(os.getpid()))
    wav = Path(tempfile.gettempdir()) / f"claude-speak-{os.getpid()}.wav"
    try:
        made = subprocess.run(
            piper + ["-m", VOICE, "--data-dir", str(VOICES), "-f", str(wav), "--", text],
            capture_output=True, text=True, check=False)
        if made.returncode != 0 or not wav.exists():
            sys.exit(f"speak: Piper failed.\n{made.stderr.strip()}")
        play(wav)
    finally:
        wav.unlink(missing_ok=True)
        try:
            if int(PID_FILE.read_text()) == os.getpid():
                PID_FILE.unlink()
        except (OSError, ValueError):
            pass


# ---------- entry ----------

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "on":
        STATE.mkdir(exist_ok=True)
        ON_FLAG.touch()
        print("Read-aloud is on.")
    elif arg == "off":
        ON_FLAG.unlink(missing_ok=True)
        stop_previous()
        print("Read-aloud is off.")
    elif arg == "status":
        print("on" if ON_FLAG.exists() else "off")
        print("voice:", VOICE)
        print("piper:", " ".join(piper_command() or ["not found"]))
    elif arg == "stop":
        stop_previous()
    elif arg == "test":
        say("Read-aloud is working.")
    elif arg in ("", "--dry-run"):
        try:
            payload = json.load(sys.stdin)
        except ValueError:
            payload = {}
        text = speakable(last_reply(payload))
        if arg == "--dry-run":
            print(text)
        elif text and ON_FLAG.exists():
            say(text)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
