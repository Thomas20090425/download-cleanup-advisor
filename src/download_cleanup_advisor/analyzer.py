from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class FileRecord:
    path: str
    size_bytes: int
    modified_utc: str
    sha256_4k: str


@dataclass
class AnalysisResult:
    scanned_path: str
    generated_at_utc: str
    file_count: int
    total_size_bytes: int
    largest_files: list[FileRecord]
    stale_files: list[FileRecord]
    duplicate_candidates: list[list[FileRecord]]


def _sha256_first_4k(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        hasher.update(f.read(4096))
    return hasher.hexdigest()


def _to_record(path: Path) -> FileRecord:
    stat = path.stat()
    modified = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return FileRecord(
        path=str(path),
        size_bytes=stat.st_size,
        modified_utc=modified,
        sha256_4k=_sha256_first_4k(path),
    )


def analyze_directory(directory: str, stale_days: int = 30, top_n: int = 15) -> AnalysisResult:
    root = Path(directory).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Directory does not exist or is not a directory: {root}")

    files = [p for p in root.rglob("*") if p.is_file()]
    now = datetime.now(tz=timezone.utc)
    stale_threshold_days = max(0, stale_days)

    records = [_to_record(p) for p in files]
    largest = sorted(records, key=lambda r: r.size_bytes, reverse=True)[:top_n]

    stale: list[FileRecord] = []
    for r in records:
        dt = datetime.strptime(r.modified_utc, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        if (now - dt).days >= stale_threshold_days:
            stale.append(r)
    stale = sorted(stale, key=lambda r: (r.size_bytes, r.modified_utc), reverse=True)[:top_n]

    groups: dict[tuple[int, str], list[FileRecord]] = {}
    for r in records:
        key = (r.size_bytes, r.sha256_4k)
        groups.setdefault(key, []).append(r)
    duplicates = [g for g in groups.values() if len(g) > 1]
    duplicates = sorted(duplicates, key=lambda g: (g[0].size_bytes, len(g)), reverse=True)[:top_n]

    total_size = sum(r.size_bytes for r in records)
    generated = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return AnalysisResult(
        scanned_path=str(root),
        generated_at_utc=generated,
        file_count=len(records),
        total_size_bytes=total_size,
        largest_files=largest,
        stale_files=stale,
        duplicate_candidates=duplicates,
    )


def to_json(result: AnalysisResult) -> str:
    data: dict[str, Any] = asdict(result)
    return json.dumps(data, indent=2)


def to_markdown(result: AnalysisResult) -> str:
    lines: list[str] = []
    lines.append("# Download Cleanup Advisor Report")
    lines.append("")
    lines.append(f"- Scanned path: `{result.scanned_path}`")
    lines.append(f"- Generated at (UTC): `{result.generated_at_utc}`")
    lines.append(f"- File count: **{result.file_count}**")
    lines.append(f"- Total size: **{result.total_size_bytes:,} bytes**")
    lines.append("")

    def render_table(title: str, rows: list[FileRecord]) -> None:
        lines.append(f"## {title}")
        if not rows:
            lines.append("_No entries._")
            lines.append("")
            return
        lines.append("| Path | Size (bytes) | Modified (UTC) |")
        lines.append("|---|---:|---|")
        for r in rows:
            lines.append(f"| `{r.path}` | {r.size_bytes:,} | {r.modified_utc} |")
        lines.append("")

    render_table("Largest Files", result.largest_files)
    render_table("Stale Files", result.stale_files)

    lines.append("## Duplicate Candidates")
    if not result.duplicate_candidates:
        lines.append("_No duplicate candidates found._")
    else:
        for i, group in enumerate(result.duplicate_candidates, start=1):
            lines.append(
                f"### Group {i} (size: {group[0].size_bytes:,} bytes, count: {len(group)})"
            )
            for r in group:
                lines.append(f"- `{r.path}`")
            lines.append("")

    lines.append("## Safety Note")
    lines.append(
        "This tool only generates recommendations. It does **not** delete any files automatically."
    )
    lines.append("")

    return "\n".join(lines)
