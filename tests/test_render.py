"""The brief page and the list of briefs (E8: REQ-08, REQ-20 to REQ-22, REQ-27, REQ-28)."""

import json
import re
import shutil
from pathlib import Path

import pytest

from citebrief.__main__ import build
from citebrief.compute import compute_day
from citebrief.config import ModelSettings
from citebrief.pipeline import write_checked
from citebrief.providers import FakeProvider
from citebrief.record import build_record
from citebrief.render import TEMPLATES, TOKENS, render_brief, render_index
from tests.test_compute import DAYS, SETTINGS, key_of

ENV = {
    "CITEBRIEF_LINK_BASE_CITEDESK": "https://desk.example.com/inquiries/",
    "CITEBRIEF_LINK_BASE_CITEBOOK": "https://book.example.com/staff/",
    "CITEBRIEF_LINK_BASE_CITETALLY": "https://tally.example.com/documents/",
}
BUSY = next(d for d in DAYS if len(key_of(d).act_today) >= 2)
QUIET = next(d for d in DAYS if key_of(d).quiet)
CLOSED = next(d for d in DAYS if key_of(d).closed_day)
MISSING = next(d for d in DAYS if key_of(d).missing_sources)


def page(day_dir: Path, tmp_path: Path) -> str:
    return build(day_dir, tmp_path, no_model=True, env=ENV).with_suffix(".html").read_text("utf-8")


@pytest.mark.parametrize("day_dir", [BUSY, QUIET, CLOSED], ids=["normal", "quiet", "closed"])
def test_the_three_sections_come_in_order(day_dir: Path, tmp_path: Path) -> None:
    """REQ-08 on a normal, a quiet, and a closed day."""
    html = page(day_dir, tmp_path)
    headings = re.findall(r"<h2>(.*?)</h2>", html)
    assert headings == ["Act today", "Today's schedule", "Since yesterday"]


def test_each_item_link_is_the_base_url_plus_the_id(tmp_path: Path) -> None:
    html = page(BUSY, tmp_path)
    links = re.findall(r'<a href="([^"]+)">Open in', html)
    expected = []
    for key in key_of(BUSY).act_today:
        source, ident = key.split(":", 1)
        if source == "citebook":  # the conversation ID; the generated days have none (BRIEF-98)
            ident = ""
        expected.append(ENV[f"CITEBRIEF_LINK_BASE_{source.upper()}"] + ident)
    assert sorted(links) == sorted(expected)


def test_a_schedule_row_links_to_its_conversation_and_a_row_without_one_has_no_link(
    tmp_path: Path,
) -> None:
    """BRIEF-100 (D-046): the link is the Citebook base + the conversation ID, or no link."""
    day_dir = tmp_path / DAYS[0].name
    shutil.copytree(DAYS[0], day_dir)
    book = json.loads((day_dir / "citebook.json").read_text(encoding="utf-8"))
    job = {
        "service_name": "Drain cleaning",
        "area": "Millrace",
        "status": "confirmed",
        "hold_expires_at": None,
        "created_at": "2026-11-20T18:00:00Z",
        "updated_at": "2026-11-20T18:00:00Z",
    }
    book["bookings"] = [
        job
        | {"reference": "CB-900001", "conversation_id": "conv-1"}
        | {"starts_at": "2026-11-24T17:00:00Z", "ends_at": "2026-11-24T19:00:00Z"},
        job
        | {"reference": "CB-900002"}
        | {"starts_at": "2026-11-24T20:00:00Z", "ends_at": "2026-11-24T22:00:00Z"},
    ]
    (day_dir / "citebook.json").write_text(json.dumps(book), encoding="utf-8")
    html = page(day_dir, tmp_path / "out")
    table = html.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    first, second = table.split("</tr>")[:2]
    link = ENV["CITEBRIEF_LINK_BASE_CITEBOOK"] + "conv-1"
    assert f'<a href="{link}">Open in Citebook (CB-900001)</a>' in first
    assert "<a " not in second


def test_the_page_has_no_control_that_sends_or_changes_anything(tmp_path: Path) -> None:
    """REQ-20: no form, no POST, no button, no script, no input."""
    for day_dir in (BUSY, QUIET, CLOSED, MISSING):
        html = page(day_dir, tmp_path).lower()
        for tag in ("<form", "<button", "<script", "<input", "<select", "<textarea", "method="):
            assert tag not in html
    index = (tmp_path / "index.html").read_text(encoding="utf-8").lower()
    assert "<form" not in index and "<script" not in index


def test_model_text_with_html_is_shown_as_text(tmp_path: Path) -> None:
    """REQ-21: planted HTML in a sentence shows as plain characters."""
    day = compute_day(BUSY, key_of(BUSY).date, SETTINGS)
    planted = '<script>alert("x")</script><b>bold</b>'
    reply = {"items": [{"item": r.key, "text": planted} for r in day.ranking.act_today]}
    outcome = write_checked(day.ranking.act_today, day.clock, FakeProvider([reply]))
    html = render_brief(build_record(day, SETTINGS, ModelSettings(), outcome), day)
    assert "<script>" not in html and "<b>bold" not in html
    assert "&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;&lt;b&gt;bold&lt;/b&gt;" in html


def test_warnings_name_the_missing_source_and_its_counts_are_not_zero(tmp_path: Path) -> None:
    html = page(MISSING, tmp_path)
    missing = key_of(MISSING).missing_sources[0]
    name = {"citedesk": "Citedesk", "citebook": "Citebook", "citetally": "Citetally"}[missing]
    assert f"<li>{name} data is missing.</li>" in html
    assert f"{name} data is missing.</li>" in html.split("Since yesterday")[1]
    assert f'<span class="source-name">{name}</span> <span class="state state-missing">' in html


def test_the_summary_tiles_come_from_code_and_never_show_0_for_a_missing_source(
    tmp_path: Path,
) -> None:
    html = page(BUSY, tmp_path)
    values = re.findall(r'<p class="tile-value">(.*?)</p>', html)
    assert values[0] == str(len(key_of(BUSY).act_today))
    missing = key_of(MISSING).missing_sources[0]
    tiles = dict(
        re.findall(
            r'<p class="tile-label">(.*?)</p>\n<p class="tile-value">(.*?)</p>',
            page(MISSING, tmp_path),
        )
    )
    if missing == "citedesk":
        assert tiles["New inquiries"] == "Missing"
    if missing == "citebook":
        assert tiles["Jobs today"] == "Missing"


def test_the_quiet_day_text_comes_from_code(tmp_path: Path) -> None:
    assert "<p>Nothing needs action today</p>" in page(QUIET, tmp_path)


def test_the_footer_is_short_and_the_full_settings_are_in_details(tmp_path: Path) -> None:
    """BRIEF-102 (D-044): one short line on screen; Details and print hold REQ-18's fields."""
    day = compute_day(BUSY, key_of(BUSY).date, SETTINGS)
    reply = {"items": [{"item": r.key, "text": "Check it."} for r in day.ranking.act_today]}
    outcome = write_checked(day.ranking.act_today, day.clock, FakeProvider([reply]))
    record = build_record(day, SETTINGS, ModelSettings(), outcome)
    footer = render_brief(record, day).split("<footer>", 1)[1]
    v = record.prompt_version
    short = f"<p>Sentences by {record.model} ({record.provider}), prompt {v}</p>"
    full = f"Prompt {record.prompt_version} · Model {record.provider} {record.model} · Settings: "
    assert short in footer
    details = footer.split('<details class="footer-details"><summary>Details</summary>', 1)[1]
    assert full + "reply_minutes_emergency=" in details.split("</details>", 1)[0]
    assert f'<p class="print-only">{full}reply_minutes_emergency=' in footer
    assert "<p>Sentences from fixed templates, no model</p>" in page(BUSY, tmp_path)
    printed = (TEMPLATES / "brief.css").read_text(encoding="utf-8").split("@media print", 1)[1]
    assert ".footer-details { display: none; }" in printed
    assert ".print-only { display: block; }" in printed


def test_print_style_hides_navigation_and_prints_link_targets() -> None:
    """REQ-22: the print rules are in the page's style sheet."""
    css = (TEMPLATES / "brief.css").read_text(encoding="utf-8")
    printed = css.split("@media print", 1)[1]
    assert "nav, .demo { display: none; }" in printed
    assert 'a[href]::after { content: " (" attr(href) ")"' in printed
    assert "color: #000" in printed


def test_the_index_lists_every_brief_newest_first(tmp_path: Path) -> None:
    """REQ-27: a past brief is chosen by its date."""
    for day_dir in (QUIET, BUSY):
        build(day_dir, tmp_path, no_model=True, env=ENV)
    files = re.findall(r'<a href="([^"]+)">', render_index(tmp_path))
    dates = sorted((key_of(QUIET).date, key_of(BUSY).date), reverse=True)
    assert files == [f"{d.isoformat()}.html" for d in dates]
    assert all((tmp_path / f).exists() for f in files)


# --- REQ-28: contrast of each text color on its background (WCAG 2 formula) ---

PAIRS = [
    ("text", "surface"),
    ("muted", "surface"),
    ("link", "surface"),
    ("text", "canvas"),
    ("muted", "canvas"),
    ("danger-text", "surface"),
    ("danger-text", "danger-bg"),
    ("success-text", "success-bg"),
    ("info-text", "info-bg"),
    ("warning-text", "warning-bg"),
    ("on-primary", "primary"),
    ("on-primary", "primary-hover"),
    ("on-primary", "danger-solid"),
    ("on-primary", "danger-solid-hover"),
    ("neutral-text", "neutral-bg"),
    ("danger-text", "neutral-bg"),
    ("link", "canvas"),
]
# Non-text parts (input borders) need 3:1 (WCAG 1.4.11).
UI_PAIRS = [
    ("input-border", "surface"),
    ("input-border", "canvas"),
    ("primary", "surface"),
    ("primary", "canvas"),
    ("focus", "surface"),
    ("focus", "canvas"),
]


def luminance(hex_color: str) -> float:
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(colors: dict[str, str], fg: str, bg: str) -> float:
    light, dark = sorted((luminance(colors[fg]), luminance(colors[bg])), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def theme_colors() -> dict[str, dict[str, str]]:
    """The hex tokens of each theme block in design/cite-tokens.css, in file order."""
    css = TOKENS.read_text(encoding="utf-8")
    light, media_dark, forced_dark = re.split(r"\n@media|\n:root\[data-theme", css)[:3]
    return {
        name: dict(re.findall(r"--cite-([\w-]+): (#[0-9a-f]{6});", block))
        for name, block in (("light", light), ("dark", media_dark), ("forced", forced_dark))
    }


def test_every_color_pair_has_a_contrast_of_4_5_or_more() -> None:
    """The shared tokens hold every color in both themes; the page only names them."""
    themes = theme_colors()
    assert themes["dark"] == themes["forced"], "the two dark blocks must hold the same values"
    assert themes["dark"].keys() == themes["light"].keys(), "each color needs a dark value"
    for name in ("light", "dark"):
        colors = themes[name]
        for fg, bg in PAIRS:
            assert contrast(colors, fg, bg) >= 4.5, f"{name}: {fg} on {bg}"
        for fg, bg in UI_PAIRS:
            assert contrast(colors, fg, bg) >= 3.0, f"{name}: {fg} on {bg}"
    page = (TEMPLATES / "brief.css").read_text(encoding="utf-8")
    screen = page.split("@media print")[0]
    assert not re.search(r"#[0-9a-f]{6}", screen), "page colors must use the tokens"


def test_focus_is_visible_and_the_page_fits_a_phone() -> None:
    css = (TEMPLATES / "brief.css").read_text(encoding="utf-8")
    assert "a:focus-visible { outline: 3px solid" in css
    assert ".table-box { overflow-x: auto; }" in css
    html = (TEMPLATES / "brief.html.j2").read_text(encoding="utf-8")
    assert 'name="viewport" content="width=device-width' in html
    assert "data-theme" not in html  # follows the system theme (D-043)
    assert "body * { background-color: transparent !important; color: #000 !important; }" in css
