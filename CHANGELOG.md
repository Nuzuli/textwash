# Changelog

## [0.1.0] - 2026-12-07

- Initial release.
- Removes invisible characters (zero-width space/joiner, word joiner, BOM, soft hyphen, Mongolian vowel separator).
- Normalizes unicode spaces, smart quotes, dashes/minus, and the ellipsis character.
- Removes control characters (keeping newline and tab), converts CRLF/CR line endings to LF, trims trailing whitespace, collapses runs of blank lines.
- Every change is counted in a report printed to stderr; `--check` mode for scripts and CI; optional `--collapse-spaces` and `--keep-blank-lines`.
