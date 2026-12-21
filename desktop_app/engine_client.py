"""Manages the unmodified C++ search engine subprocess (src.exe)."""

import subprocess
import threading
import time
from pathlib import Path

from .parser import (
    SearchResponse,
    is_plot_tf_line,
    is_plot_time_line,
    parse_search_output,
)


def find_project_root() -> Path:
    """Return the mini-search-engine repository root directory."""
    return Path(__file__).resolve().parent.parent


def find_engine_executable(project_root: Path | None = None) -> Path | None:
    """Locate a compiled executable for the C++ search engine."""
    root = project_root or find_project_root()
    candidates = [
        root / "src" / "x64" / "Release" / "src.exe",
        root / "src" / "x64" / "Debug" / "src.exe",
        root / "src" / "src.exe",
        root / "src" / "search_engine.exe",
        root / "build" / "search_engine.exe",
        root / "build" / "src.exe",
        root / "x64" / "Release" / "src.exe",
        root / "x64" / "Debug" / "src.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def read_last_cpp_search_time(project_root: Path) -> float | None:
    """Read the most recent SearchTime value recorded by src.exe in CSV."""
    csv_path = project_root / "data" / "benchmark" / "search_performance.csv"
    if not csv_path.is_file():
        return None
    try:
        with csv_path.open("r", encoding="utf-8", errors="replace") as f:
            lines = [line.strip() for line in f if line.strip()]
        if len(lines) < 2:
            return None
        parts = lines[-1].split(",")
        if len(parts) >= 2:
            return float(parts[1])
    except (OSError, ValueError):
        return None
    return None


class SearchEngineClient:
    """Communicates with src/main.cpp over standard input and output."""

    def __init__(self, project_root: Path, executable_path: Path | None = None) -> None:
        self.project_root = project_root
        self.executable_path = executable_path or find_engine_executable(project_root)
        self.process: subprocess.Popen[str] | None = None
        self.needs_continue_flag = False
        self._lock = threading.Lock()
        self.startup_log: list[str] = []

    def is_running(self) -> bool:
        """Return True when the C++ subprocess is currently alive."""
        return self.process is not None and self.process.poll() is None

    def start(self) -> list[str]:
        """Launch the C++ binary and wait for its initial prompt."""
        with self._lock:
            self._stop_locked()
            self.startup_log.clear()

            if not self.executable_path or not self.executable_path.is_file():
                raise FileNotFoundError(
                    "Compiled C++ executable not found. Build src/src.sln in Visual Studio "
                    "or compile src/*.cpp with g++, then select the executable."
                )

            # src/main.cpp computes the project root using fs::current_path().parent_path(),
            # so running it with cwd=<project_root>/src ensures it finds data/docs and data/benchmark.
            working_dir = self.project_root / "src"
            if not working_dir.is_dir():
                working_dir = self.executable_path.parent

            creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            self.process = subprocess.Popen(
                [str(self.executable_path)],
                cwd=str(working_dir),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=creation_flags,
            )
            self.needs_continue_flag = False

            # Read until the engine prints its first "Enter a Word:" prompt.
            while True:
                line = self.process.stdout.readline() if self.process.stdout else ""
                if not line:
                    exit_code = self.process.poll()
                    raise RuntimeError(
                        f"C++ engine exited unexpectedly during startup (exit code {exit_code})."
                    )
                clean = line.rstrip("\r\n")
                self.startup_log.append(clean)
                if "Enter a Word:" in clean:
                    break

            return list(self.startup_log)

    def search(self, query: str) -> SearchResponse:
        """Send one search query to the running C++ engine and parse its response."""
        with self._lock:
            if not self.is_running() or not self.process or not self.process.stdin or not self.process.stdout:
                raise RuntimeError("The search engine process is not running.")

            start_perf = time.perf_counter()

            # After the first query, src/main.cpp waits for:
            #   cin >> n; cin.ignore();
            # Sending "1\n" tells the loop to continue to the next search.
            if self.needs_continue_flag:
                self.process.stdin.write("1\n")
                self.process.stdin.flush()

            self.process.stdin.write(f"{query}\n")
            self.process.stdin.flush()
            self.needs_continue_flag = True

            raw_lines: list[str] = []
            saw_plot_time = False

            # Stop reading right after plot_wordfreq status because the trailing
            # "Enter 1 to continue or other to quit" prompt has no newline/flush.
            while True:
                line = self.process.stdout.readline()
                if not line:
                    break
                clean = line.rstrip("\r\n")
                raw_lines.append(clean)

                if not saw_plot_time and is_plot_time_line(clean):
                    saw_plot_time = True
                    continue
                if saw_plot_time and is_plot_tf_line(clean):
                    break

            ui_elapsed_ms = (time.perf_counter() - start_perf) * 1000.0
            response = parse_search_output(query, raw_lines)
            response.ui_elapsed_ms = ui_elapsed_ms
            response.cpp_elapsed_ms = read_last_cpp_search_time(self.project_root)
            return response

    def stop(self) -> None:
        """Stop the C++ subprocess gracefully."""
        with self._lock:
            self._stop_locked()

    def _stop_locked(self) -> None:
        if self.process is None:
            return
        if self.process.poll() is None:
            try:
                if self.needs_continue_flag and self.process.stdin:
                    self.process.stdin.write("0\n")
                    self.process.stdin.flush()
                self.process.wait(timeout=1.5)
            except (OSError, subprocess.TimeoutExpired):
                try:
                    self.process.terminate()
                    self.process.wait(timeout=1.5)
                except (OSError, subprocess.TimeoutExpired):
                    self.process.kill()
        self.process = None
        self.needs_continue_flag = False
