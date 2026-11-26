"""``phx.timeline.refresh``: the supervisor keeps the generated timeline current (ADR-0030)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from phx import timeline

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "phase_timeline.py"
PLAN = Path(__file__).parent / "fixtures" / "timeline" / "modern.md"


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    ).stdout


def project(root: Path) -> Path:
    git(root, "init", "-q", "-b", "main")
    for k, v in (("user.email", "t@example.invalid"), ("user.name", "T")):
        git(root, "config", k, v)
    git(root, "config", "commit.gpgsign", "false")
    shutil.copy(PLAN, root / "XYZ_IMPLEMENTATION_PLAN.md")
    (root / "scripts").mkdir()
    shutil.copy(SCRIPT, root / "scripts" / "phase_timeline.py")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs(plan): bootstrap")
    return root


def test_stale_timeline_is_refreshed_in_its_own_commit(tmp_path: Path) -> None:
    root = project(tmp_path)
    result = timeline.refresh(root)
    assert result.committed, result.reason
    assert git(root, "log", "-1", "--format=%s").strip() == timeline.SUBJECT
    assert git(root, "status", "--porcelain").strip() == ""
    again = timeline.refresh(root)
    assert not again.committed and again.reason == "up to date"


def test_grow_redraws_an_up_to_date_timeline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = project(tmp_path)
    monkeypatch.setattr(timeline.time, "strftime", lambda _fmt: "2030-01-01 10:00 CST")
    assert timeline.refresh(root).committed
    assert timeline.refresh(root, grow=True).reason == "up to date"  # same minute: no change
    monkeypatch.setattr(timeline.time, "strftime", lambda _fmt: "2030-01-01 10:40 CST")
    assert timeline.refresh(root).reason == "up to date"  # not stale: only growth redraws
    grown = timeline.refresh(root, grow=True)
    assert grown.committed, grown.reason
    assert (
        subprocess.run(
            ["python3", "scripts/phase_timeline.py", "--check"], cwd=root, check=False
        ).returncode
        == 0
    )


def test_refuses_on_dirty_or_wrong_branch_or_locked(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / "XYZ_IMPLEMENTATION_PLAN.md").write_text("changed\n")
    assert "uncommitted" in timeline.refresh(root).reason
    git(root, "checkout", "-q", "--", "XYZ_IMPLEMENTATION_PLAN.md")
    (root / ".git" / "index.lock").write_text("")
    assert "locked" in timeline.refresh(root).reason
    (root / ".git" / "index.lock").unlink()
    git(root, "checkout", "-q", "-b", "phase-05-x")
    assert "not on main" in timeline.refresh(root).reason
    assert git(root, "status", "--porcelain").strip() == ""


def test_no_script_is_a_quiet_no_op(tmp_path: Path) -> None:
    assert timeline.refresh(tmp_path).reason == "no scripts/phase_timeline.py"


def test_untracked_and_brainstorm_files_do_not_block_the_refresh(tmp_path: Path) -> None:
    root = project(tmp_path)
    (root / "scratch.txt").write_text("x")
    (root / "XYZ_Brainstorming.md").write_text("**2026-10-20 08:00**  Idea\n")
    result = timeline.refresh(root)
    assert result.committed, result.reason
    assert git(root, "status", "--porcelain").splitlines() == [
        "?? XYZ_Brainstorming.md",
        "?? scratch.txt",
    ]
    # a tracked brainstorm document being edited does not block it either
    git(root, "add", "XYZ_Brainstorming.md")
    git(root, "commit", "-q", "-m", "docs: brainstorm")
    (root / "XYZ_Brainstorming.md").write_text(
        "**2026-10-20 08:00**  Idea\n**2026-10-20 08:10**  More\n"
    )
    edited = timeline.refresh(root)  # 2 entries now: the stale bar is redrawn
    assert edited.committed, edited.reason


def test_rewritten_merged_times_still_refresh_and_say_so(tmp_path: Path) -> None:
    # ADR-0038: --check exits 3; the refresh still runs and its reason carries the warning.
    root = project(tmp_path)
    plan = root / "XYZ_IMPLEMENTATION_PLAN.md"
    lines = plan.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.startswith("- **Timeline:**") and ("1111111" in line or "2222222" in line):
            lines[i] = line.split(" · finished ", 1)[0] + (
                " · finished 2026-11-26 01:34 CST · merged 2026-11-26 01:34 CST"
            )
    plan.write_text("\n".join(lines) + "\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "docs: a close-out that rewrote two phases")
    result = timeline.refresh(root)
    assert "generator warning: merged phase times rewritten" in result.reason, result.reason
