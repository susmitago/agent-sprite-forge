"""tools/check_links.py on small Markdown trees."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_links  # noqa: E402


def broken(tmp_path: Path, text: str) -> list[tuple[str, str]]:
    (tmp_path / "doc.md").write_text(text, encoding="utf-8")
    return [(target, why) for _, target, why in check_links.check(tmp_path, [tmp_path / "doc.md"])]


@pytest.mark.parametrize("name, link", [
    ("a,b.png", "![x](a,b.png)"),
    ("a,b.png", '<img src="a,b.png">'),
    ("a (1).png", "![x](<a (1).png>)"),
    ("a_(1).png", '![x](a_(1).png "title")'),
    ("a.png", "<img srcset='a.png 1x, a.png 2x'>"),
])
def test_existing_files_are_found(tmp_path: Path, name: str, link: str) -> None:
    assert broken(tmp_path, link)
    (tmp_path / name).write_bytes(b"")
    assert broken(tmp_path, link) == []


def test_each_missing_srcset_entry_is_reported(tmp_path: Path) -> None:
    assert broken(tmp_path, '<img srcset="a.png 1x, b.png 2x">') == [("a.png", "missing file"), ("b.png", "missing file")]


def test_a_fence_ends_only_at_its_own_length(tmp_path: Path) -> None:
    text = "````md\n```\n[x](in-1.md)\n```\n[x](in-2.md)\n````\n[x](out.md)\n\n1. a\n   ```\n   [x](in-3.md)\n   ```\n"
    assert broken(tmp_path, text) == [("out.md", "missing file")]


def test_a_linked_heading_is_anchored_by_its_text(tmp_path: Path) -> None:
    assert broken(tmp_path, "## The [tool](https://x.test) `run`\n\n[x](#the-tool-run)\n[x](#the-toolhttpsxtest-run)\n") == [
        ("#the-toolhttpsxtest-run", "missing anchor")]
