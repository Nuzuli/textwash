"""Core cleaning rules for textwash.

Every rule is counted in a :class:`Report`, so the user can see exactly
what was changed — textwash never alters text silently.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Characters that ride along when text is copied from AI chats, web pages,
# PDFs and word processors. They are invisible in most editors but break
# forms, code, search and string comparisons.
INVISIBLE_CHARS = frozenset(
    "\u200b"  # zero-width space
    "\u200c"  # zero-width non-joiner
    "\u200d"  # zero-width joiner
    "\u2060"  # word joiner
    "\ufeff"  # byte order mark / zero-width no-break space
    "\u00ad"  # soft hyphen
    "\u180e"  # Mongolian vowel separator
)

# Space look-alikes that are not the plain ASCII space.
UNICODE_SPACES = frozenset(
    "\u00a0"  # no-break space
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u202f"  # narrow no-break space
    "\u205f"  # medium mathematical space
    "\u3000"  # ideographic space
)

SMART_QUOTES = {
    "\u2018": "'",  # left single quotation mark
    "\u2019": "'",  # right single quotation mark
    "\u201a": "'",  # single low-9 quotation mark
    "\u201b": "'",  # single high-reversed-9 quotation mark
    "\u2032": "'",  # prime
    "\u201c": '"',  # left double quotation mark
    "\u201d": '"',  # right double quotation mark
    "\u201e": '"',  # double low-9 quotation mark
    "\u2033": '"',  # double prime
}

DASHES = {
    "\u2013": "-",  # en dash
    "\u2014": "-",  # em dash
    "\u2015": "-",  # horizontal bar
    "\u2212": "-",  # minus sign
}

ELLIPSIS = "\u2026"  # horizontal ellipsis -> "..."


@dataclass
class Report:
    """Counts of everything one cleaning pass changed."""

    invisible_removed: int = 0
    spaces_normalized: int = 0
    quotes_normalized: int = 0
    dashes_normalized: int = 0
    ellipses_normalized: int = 0
    control_removed: int = 0
    line_endings_normalized: int = 0
    trailing_ws_trimmed: int = 0
    blank_lines_collapsed: int = 0
    spaces_collapsed: int = 0
    chars_before: int = 0
    chars_after: int = 0

    @property
    def total_changes(self) -> int:
        return (
            self.invisible_removed
            + self.spaces_normalized
            + self.quotes_normalized
            + self.dashes_normalized
            + self.ellipses_normalized
            + self.control_removed
            + self.line_endings_normalized
            + self.trailing_ws_trimmed
            + self.blank_lines_collapsed
            + self.spaces_collapsed
        )

    def summary_lines(self) -> list[str]:
        rows = [
            ("invisible characters removed", self.invisible_removed),
            ("unicode spaces normalized", self.spaces_normalized),
            ("smart quotes normalized", self.quotes_normalized),
            ("dashes normalized", self.dashes_normalized),
            ("ellipses expanded", self.ellipses_normalized),
            ("control characters removed", self.control_removed),
            ("line endings normalized", self.line_endings_normalized),
            ("lines with trailing whitespace trimmed", self.trailing_ws_trimmed),
            ("extra blank lines collapsed", self.blank_lines_collapsed),
            ("repeated spaces collapsed", self.spaces_collapsed),
        ]
        lines = [f"{label}: {count}" for label, count in rows if count]
        lines.append(f"characters: {self.chars_before} -> {self.chars_after}")
        return lines


def _is_control(ch: str) -> bool:
    code = ord(ch)
    return (code < 0x20 and ch not in "\n\t") or code == 0x7F or 0x80 <= code <= 0x9F


def clean_text(
    text: str,
    *,
    collapse_spaces: bool = False,
    keep_blank_lines: bool = False,
) -> tuple[str, Report]:
    """Return ``(cleaned_text, report)`` for *text*.

    Conservative by default: indentation and single blank lines are kept.
    ``collapse_spaces=True`` also squeezes repeated spaces inside lines;
    ``keep_blank_lines=True`` leaves runs of blank lines untouched.
    """
    report = Report(chars_before=len(text))

    # 1. Line endings: CRLF and lone CR become LF.
    report.line_endings_normalized = text.count("\r\n") + text.count("\r") - text.count("\r\n")
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 2. Per-character pass: invisibles, spaces, quotes, dashes, ellipsis, controls.
    out: list[str] = []
    for ch in text:
        if ch in INVISIBLE_CHARS:
            report.invisible_removed += 1
        elif ch in UNICODE_SPACES:
            out.append(" ")
            report.spaces_normalized += 1
        elif ch in SMART_QUOTES:
            out.append(SMART_QUOTES[ch])
            report.quotes_normalized += 1
        elif ch in DASHES:
            out.append("-")
            report.dashes_normalized += 1
        elif ch == ELLIPSIS:
            out.append("...")
            report.ellipses_normalized += 1
        elif _is_control(ch):
            report.control_removed += 1
        else:
            out.append(ch)
    text = "".join(out)

    # 3. Trailing whitespace per line (indentation is preserved).
    lines = text.split("\n")
    trimmed_lines = []
    for line in lines:
        stripped = line.rstrip(" \t")
        if stripped != line:
            report.trailing_ws_trimmed += 1
        trimmed_lines.append(stripped)
    text = "\n".join(trimmed_lines)

    # 4. Optional: squeeze repeated spaces inside lines (leading indent kept).
    if collapse_spaces:
        squeezed = []
        for line in text.split("\n"):
            indent_len = len(line) - len(line.lstrip(" "))
            body = line[indent_len:]
            new_body, n = re.subn(r" {2,}", " ", body)
            report.spaces_collapsed += n
            squeezed.append(line[:indent_len] + new_body)
        text = "\n".join(squeezed)

    # 5. Collapse 3+ newlines down to one blank line.
    if not keep_blank_lines:
        text, n = re.subn(r"\n{3,}", "\n\n", text)
        report.blank_lines_collapsed = n

    report.chars_after = len(text)
    return text, report
