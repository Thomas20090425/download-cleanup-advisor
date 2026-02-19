from __future__ import annotations

from pathlib import Path

from download_cleanup_advisor.analyzer import analyze_directory, to_json, to_markdown


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def test_analyze_directory_basic(tmp_path: Path) -> None:
    _write(tmp_path / "a.txt", b"hello")
    _write(tmp_path / "b.txt", b"hello")
    _write(tmp_path / "sub" / "c.bin", b"x" * 100)

    result = analyze_directory(str(tmp_path), stale_days=0, top_n=10)

    assert result.file_count == 3
    assert result.total_size_bytes == 110
    assert len(result.largest_files) == 3
    assert len(result.stale_files) == 3
    assert any(len(group) == 2 for group in result.duplicate_candidates)


def test_output_formats(tmp_path: Path) -> None:
    _write(tmp_path / "sample.txt", b"abc")
    result = analyze_directory(str(tmp_path), stale_days=0, top_n=5)

    md = to_markdown(result)
    js = to_json(result)

    assert "Download Cleanup Advisor Report" in md
    assert '"file_count": 1' in js
