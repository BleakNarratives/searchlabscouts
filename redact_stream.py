#!/usr/bin/env python3
import os
import re
import sys

SECRET_RES = (
    re.compile(r"(?i)(authorization\s*[:=]\s*bearer\s+)[^\s,;]+"),
    re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|secret|password|token)(\s*[=:]\s*['\"]?)[^\s,'\";]+"),
    re.compile(r"\b(?:AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|sk-or-v1-[a-f0-9]{32,}|gsk_[A-Za-z0-9]{30,})\b"),
)


def redact_text(text):
    for pattern in SECRET_RES:
        text = pattern.sub(
            lambda match: "".join(match.group(i) or "" for i in range(1, match.lastindex + 1)) + "[REDACTED]"
            if match.lastindex else "[REDACTED]",
            text,
        )
    return text


def main(path):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, mode=0o700, exist_ok=True)
    os.chmod(parent, 0o700)
    fd = os.open(path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
    os.fchmod(fd, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as log:
        for raw_line in sys.stdin.buffer:
            sys.stdout.buffer.write(raw_line)
            sys.stdout.buffer.flush()
            log.write(redact_text(raw_line.decode("utf-8", errors="replace")))
            log.flush()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: redact_stream.py <private-log-path>")
    main(sys.argv[1])
