"""Reads benchmark CSVs, document files, and invokes the existing Python stats module."""

import csv
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DocumentInfo:
    """Metadata for a single file inside data/docs."""

    name: str
    path: Path
    extension: str
    indexed: bool
    size_bytes: int
    word_count: int


def run_existing_stats_script(project_root: Path) -> str:
    """Run the unmodified python/stats.py statistic() function via subprocess."""
    python_dir = project_root / "python"
    if not (python_dir / "stats.py").is_file():
        raise FileNotFoundError(f"Could not find stats.py in {python_dir}")

    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    result = subprocess.run(
        [sys.executable, "-c", "import stats; stats.statistic()"],
        cwd=str(python_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=creation_flags,
        timeout=30,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Failed to run python/stats.py")
    return "Updated data/benchmark/stats.csv using python/stats.py."


def load_search_performance(project_root: Path) -> list[tuple[str, float]]:
    """Return average search time (ms) grouped by word count."""
    csv_path = project_root / "data" / "benchmark" / "search_performance.csv"
    if not csv_path.is_file():
        return []

    grouped: dict[int, list[float]] = {}
    with csv_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                words = int((row.get("Words") or "").strip())
                elapsed = float((row.get("SearchTime") or "").strip())
            except ValueError:
                continue
            grouped.setdefault(words, []).append(elapsed)

    averaged = [
        (str(word_count), sum(times) / len(times))
        for word_count, times in sorted(grouped.items())
    ]
    return averaged


def load_document_stats(project_root: Path) -> list[tuple[str, float]]:
    """Return (metric, value) rows from data/benchmark/stats.csv."""
    csv_path = project_root / "data" / "benchmark" / "stats.csv"
    if not csv_path.is_file():
        return []

    items: list[tuple[str, float]] = []
    with csv_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            metric = (row.get("Metric") or "").strip()
            raw_val = (row.get("Value") or "").strip()
            if not metric:
                continue
            try:
                items.append((metric, float(raw_val)))
            except ValueError:
                continue
    return items


def load_word_frequency(project_root: Path, limit: int = 12) -> list[tuple[str, int]]:
    """Return top (word, frequency) pairs from data/benchmark/wordfrequency.csv."""
    csv_path = project_root / "data" / "benchmark" / "wordfrequency.csv"
    if not csv_path.is_file():
        return []

    items: list[tuple[str, int]] = []
    with csv_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.reader(f)
        header_skipped = False
        for row in reader:
            if not row:
                continue
            if not header_skipped and row[0].strip().lower() == "word":
                header_skipped = True
                continue
            if len(row) < 2:
                continue
            word = row[0].strip()
            raw_freq = row[-1].strip()
            if not word:
                continue
            try:
                items.append((word, int(raw_freq)))
            except ValueError:
                continue

    items.sort(key=lambda pair: (-pair[1], pair[0]))
    return items[:limit]


def list_documents(project_root: Path) -> list[DocumentInfo]:
    """List files inside data/docs and mark which ones the C++ engine indexes."""
    docs_dir = project_root / "data" / "docs"
    if not docs_dir.is_dir():
        return []

    infos: list[DocumentInfo] = []
    for entry in sorted(docs_dir.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_file():
            continue
        ext = entry.suffix.lower()
        indexed = ext == ".txt"
        size_bytes = entry.stat().st_size
        word_count = 0
        if indexed:
            try:
                text = entry.read_text(encoding="utf-8", errors="replace")
                word_count = len(text.split())
            except OSError:
                word_count = 0
        infos.append(
            DocumentInfo(
                name=entry.name,
                path=entry,
                extension=ext or "(none)",
                indexed=indexed,
                size_bytes=size_bytes,
                word_count=word_count,
            )
        )
    return infos


def read_document_text(project_root: Path, doc_name: str) -> str:
    """Safely read the text contents of a document inside data/docs."""
    docs_dir = (project_root / "data" / "docs").resolve()
    target = (docs_dir / doc_name).resolve()
    if target.parent != docs_dir or not target.is_file():
        return f"Document not found: {doc_name}"
    try:
        return target.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"Could not read {doc_name}: {exc}"
