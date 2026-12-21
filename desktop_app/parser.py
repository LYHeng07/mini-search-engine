"""Parser for the raw stdout produced by the unmodified C++ search engine."""

from dataclasses import dataclass, field


PLOT_TIME_OK = "Plot time file successfully saved"
PLOT_TF_OK = "Plot word frequency file successfully saved"
CSV_ERROR = "CSV FILE CAN'T OPEN"


@dataclass
class MatchGroup:
    """One matched or suggested term and its TF-IDF ranked document names."""

    word: str
    documents: list[str] = field(default_factory=list)


@dataclass
class SearchResponse:
    """Structured representation of a single search turn from src.exe."""

    query: str
    status: str  # "exact", "suggestion", "not_found", or "unknown"
    message: str
    groups: list[MatchGroup] = field(default_factory=list)
    plot_time_status: str = ""
    plot_tf_status: str = ""
    raw_lines: list[str] = field(default_factory=list)
    cpp_elapsed_ms: float | None = None
    ui_elapsed_ms: float | None = None


def is_plot_time_line(line: str) -> bool:
    """Return True if a stdout line contains the plot_time save status."""
    return PLOT_TIME_OK in line or CSV_ERROR in line


def is_plot_tf_line(line: str) -> bool:
    """Return True if a stdout line contains the plot_wordfreq save status."""
    return PLOT_TF_OK in line or CSV_ERROR in line


def _extract_status_token(line: str) -> tuple[str, str]:
    """Split any prefix text from a known save-status message.

    In src/main.cpp, "Word Not Exist !!!" has no trailing newline, so it can
    be joined directly onto "Plot time file successfully saved" on one line.
    For example:
        "Word Not Exist !!!Plot time file successfully saved"
    splits into:
        ("Word Not Exist !!!", "Plot time file successfully saved")
    """
    for token in (PLOT_TIME_OK, PLOT_TF_OK, CSV_ERROR):
        if token in line:
            prefix = line.split(token, 1)[0].strip()
            return prefix, token
    return line.strip(), ""


def parse_search_output(query: str, raw_lines: list[str]) -> SearchResponse:
    """Parse raw stdout lines from one query cycle of src.exe."""
    response = SearchResponse(
        query=query,
        status="unknown",
        message="",
        raw_lines=list(raw_lines),
    )

    current_group: MatchGroup | None = None
    cleaned_lines: list[str] = []

    for raw in raw_lines:
        line = raw.strip()
        if not line:
            continue

        # Ignore prompts emitted by the C++ loop around the query output.
        if line == "Enter a Word:":
            continue
        if line.startswith("Enter 1 to continue or other to quit"):
            remainder = line.removeprefix("Enter 1 to continue or other to quit").strip()
            if not remainder or remainder == "Enter a Word:":
                continue
            line = remainder

        # Check for the two save-status lines at the end of each query.
        prefix, token = _extract_status_token(line)
        if token:
            if prefix:
                cleaned_lines.append(prefix)
            if token == PLOT_TIME_OK:
                response.plot_time_status = token
            elif token == PLOT_TF_OK:
                response.plot_tf_status = token
            elif token == CSV_ERROR:
                if not response.plot_time_status:
                    response.plot_time_status = token
                else:
                    response.plot_tf_status = token
            continue

        cleaned_lines.append(line)

    for line in cleaned_lines:
        if "Successfully found" in line:
            response.status = "exact"
            response.message = "Exact match found."
        elif "You may want to search" in line:
            response.status = "suggestion"
            response.message = "Exact word not found. Showing closest suggestions:"
        elif "Word Not Exist" in line:
            # src.exe prints "Word Not Exist!!!" before "You may want to search :"
            # for suggestions, and "Word Not Exist !!!" when nothing matched.
            if response.status == "unknown":
                response.status = "not_found"
                response.message = "Word does not exist in the indexed documents."
        elif line == "Result :":
            continue
        elif line.startswith("Word :"):
            word = line.split(":", 1)[1].strip()
            current_group = MatchGroup(word=word)
            response.groups.append(current_group)
        elif line.startswith("Document_name :"):
            doc_name = line.split(":", 1)[1].strip()
            if current_group is None:
                current_group = MatchGroup(word=query)
                response.groups.append(current_group)
            current_group.documents.append(doc_name)

    # If suggestions were returned, prefer the suggestion status over not_found.
    if response.groups and response.status == "not_found":
        response.status = "suggestion"
        response.message = "Exact word not found. Showing closest suggestions:"

    if response.status == "unknown":
        if response.groups:
            response.status = "exact"
            response.message = "Results returned."
        else:
            response.message = "No matching results returned."

    return response
