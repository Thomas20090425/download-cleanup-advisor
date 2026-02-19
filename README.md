# Download Cleanup Advisor

A practical CLI tool that scans a folder (especially `~/Downloads`) and generates a **safe cleanup report** highlighting large files, stale files, and duplicate candidates.

## Problem

Downloads folders become cluttered quickly with installers, duplicate files, and old archives. Manually identifying what can be cleaned is tedious and error-prone.

## Solution

`download-cleanup-advisor` provides a read-only analysis workflow:

- identifies the largest files consuming space,
- flags stale files older than a configurable threshold,
- detects duplicate candidates using `(size + SHA256(first 4KB))` grouping,
- outputs either Markdown or JSON for review/automation.

It does **not** delete files, reducing accidental data loss risk.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e . pytest ruff
```

## Usage

### Basic scan (Markdown to terminal)

```bash
dca ~/Downloads
```

### Write JSON report

```bash
dca ~/Downloads --format json --out report.json
```

### Tight stale threshold and shorter top lists

```bash
dca ~/Downloads --stale-days 14 --top 10 --out cleanup-report.md
```

## Architecture

- `src/download_cleanup_advisor/analyzer.py`
  - file traversal, metadata collection, stale detection, duplicate grouping
  - renderer functions for Markdown and JSON
- `src/download_cleanup_advisor/cli.py`
  - argparse interface and output handling
- `tests/test_analyzer.py`
  - unit tests for analysis behavior and output formats

## Limitations

- Duplicate detection uses hash of first 4KB for speed, so it returns **candidates**, not cryptographic full-file certainty.
- Very large directories can take noticeable time due to file traversal.
- Timestamp-based stale detection relies on filesystem modification times.

## Future Improvements

- Optional full-file hashing mode for exact duplicate confirmation.
- Ignore/include patterns (e.g., skip `.git`, include only media types).
- Optional interactive TUI for approve-and-delete workflow.
- Export summary metrics in CSV.

## Attribution and Licenses

- Original implementation by **Thomas20090425**.
- Inspired by common Unix disk-inspection workflows (`du`, `find`) and Python standard-library CLI patterns.
- No third-party code was copied into this repository.
- License: **MIT** (see `LICENSE`).

## Creator Credit

Created and maintained by **Thomas20090425**.

---
Created in UTC: **2026-02-19**
