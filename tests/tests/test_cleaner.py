from textwash import clean_text


def test_removes_zero_width_characters():
    dirty = "Chat\u200bGPT\u200d said\ufeff hello"
    cleaned, report = clean_text(dirty)
    assert cleaned == "ChatGPT said hello"
    assert report.invisible_removed == 3


def test_removes_soft_hyphen_and_word_joiner():
    cleaned, report = clean_text("infor\u00admation\u2060 systems")
    assert cleaned == "information systems"
    assert report.invisible_removed == 2


def test_normalizes_nbsp_and_unicode_spaces():
    cleaned, report = clean_text("hello\u00a0world\u2003again\u3000!")
    assert cleaned == "hello world again !"
    assert report.spaces_normalized == 3


def test_normalizes_smart_quotes():
    cleaned, report = clean_text("\u201cHello,\u201d she \u2018said\u2019.")
    assert cleaned == '"Hello," she \'said\'.'
    assert report.quotes_normalized == 4


def test_normalizes_dashes_and_minus():
    cleaned, report = clean_text("pages 10\u201315 \u2014 really\u2212yes")
    assert cleaned == "pages 10-15 - really-yes"
    assert report.dashes_normalized == 3


def test_expands_ellipsis():
    cleaned, report = clean_text("wait\u2026 for it")
    assert cleaned == "wait... for it"
    assert report.ellipses_normalized == 1


def test_removes_control_characters_but_keeps_newline_and_tab():
    cleaned, report = clean_text("a\x00b\x07c\nd\te\x7ff")
    assert cleaned == "abc\nd\tef"
    assert report.control_removed == 3


def test_normalizes_crlf_line_endings():
    cleaned, report = clean_text("one\r\ntwo\rthree")
    assert cleaned == "one\ntwo\nthree"
    assert report.line_endings_normalized == 2


def test_trims_trailing_whitespace_keeps_indent():
    cleaned, report = clean_text("  indented  \nplain\t \n")
    assert cleaned == "  indented\nplain\n"
    assert report.trailing_ws_trimmed == 2


def test_collapses_extra_blank_lines():
    cleaned, report = clean_text("a\n\n\n\n\nb")
    assert cleaned == "a\n\nb"
    assert report.blank_lines_collapsed == 1


def test_keep_blank_lines_option():
    cleaned, report = clean_text("a\n\n\n\nb", keep_blank_lines=True)
    assert cleaned == "a\n\n\n\nb"
    assert report.blank_lines_collapsed == 0


def test_collapse_spaces_option():
    cleaned, report = clean_text("too   many    spaces", collapse_spaces=True)
    assert cleaned == "too many spaces"
    assert report.spaces_collapsed == 2


def test_spaces_not_collapsed_by_default():
    cleaned, _ = clean_text("too   many spaces")
    assert cleaned == "too   many spaces"


def test_clean_text_is_unchanged():
    text = "Just a plain sentence.\nWith two lines.\n"
    cleaned, report = clean_text(text)
    assert cleaned == text
    assert report.total_changes == 0


def test_report_counts_characters():
    _, report = clean_text("a\u200bb")
    assert report.chars_before == 3
    assert report.chars_after == 2
