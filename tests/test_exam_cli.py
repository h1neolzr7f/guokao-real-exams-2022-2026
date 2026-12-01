"""Integrity & CLI tests for guokao-real-exams-2022-2026."""
from __future__ import annotations

import json

from tools.exam_cli import audit_archive, main


def test_archive_audit_passes() -> None:
    rep = audit_archive()
    assert rep["ok"] is True
    assert rep["xingce_papers"] == 15
    assert rep["xingce_questions"] == 1974
    assert rep["missing_stem"] == 0


def test_cli_summary_and_search(capsys) -> None:
    assert main(["summary"]) == 0
    s = json.loads(capsys.readouterr().out)
    assert s["total_xingce"] == 1974
    assert len(s["by_paper"]) == 15

    assert main(["search", "人工智能", "--limit", "3"]) == 0
    res = json.loads(capsys.readouterr().out)
    assert res["total_hits"] >= 1
