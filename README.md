# textwash

**Clean pasted text.** Remove the invisible characters, smart quotes and weird
spaces that ride along when you copy text from AI chats, web pages, PDFs and
Word — the ones you can't see, but that break forms, code, search and string
comparisons.

Zero dependencies. Python standard library only.

## Install

```bash
pip install textwash
```

## Usage

```bash
# Clean a file, print to stdout (report goes to stderr)
textwash notes.txt

# Clean a file into another file
textwash notes.txt -o notes-clean.txt

# Pipe through it
cat draft.md | textwash > draft-clean.md

# CI / scripts: fail if a file is dirty, change nothing
textwash --check README.md
```

## What it fixes

| Problem | Example | Becomes |
| --- | --- | --- |
| Zero-width characters (U+200B, U+200D, BOM, soft hyphens) | `Chat<ZWSP>GPT` | `ChatGPT` |
| No-break & unicode spaces | `hello<NBSP>world` | `hello world` |
| Smart quotes | “like this” | `"like this"` |
| Em/en dashes, minus sign | `10–15 — ok` | `10-15 - ok` |
| Ellipsis character | `wait…` | `wait...` |
| Control characters | `a<BEL>b` | `ab` |
| CRLF line endings | Windows files | LF |
| Trailing whitespace | `line␣␣` | `line` |
| Runs of blank lines | 4 empty lines | 1 empty line |

Every change is **counted and reported** — textwash never alters text silently:

```
$ textwash draft.txt -o draft-clean.txt
invisible characters removed: 3
unicode spaces normalized: 12
smart quotes normalized: 8
dashes normalized: 2
characters: 1043 -> 1028
```

Conservative by default: indentation and single blank lines are preserved.
Two opt-in extras:

- `--collapse-spaces` — squeeze repeated spaces inside lines into one.
- `--keep-blank-lines` — leave runs of blank lines untouched.

## Why?

Text copied out of ChatGPT and similar tools often contains zero-width
characters. Text from Word brings smart quotes that break shell commands and
code. Text from PDFs and web pages brings no-break spaces that make search
and `diff` lie to you. `textwash` is the five-second rinse before you paste
into a form, a codebase, a document or a submission box.

## Library use

```python
from textwash import clean_text

cleaned, report = clean_text(dirty_text)
print(report.total_changes)
```

## Development

```bash
pip install -e .
python -m pytest
```

## License

MIT
