# Mini Search Engine

A lightweight search engine built with **C++ and Python**, designed to explore fundamental information retrieval techniques, data structures, and search algorithms.

The project implements a document search system from scratch—covering indexing, keyword retrieval, partial-match suggestions, and TF-IDF ranking—paired with Python benchmarking scripts and a Tkinter desktop frontend.

## Features

### Core Search Engine (C++)

- **Tokenization** – Splits text into lowercase words containing letters, numbers, and punctuation (`tokenize.cpp`).
- **Inverted Index** – Maps unique terms to the document IDs in which they appear (`inverted_text.cpp`).
- **Keyword Search** – Finds exact matches and falls back to closest-term suggestions when no exact match exists.
- **TF-IDF Ranking** – Ranks matching documents using `TF * (ln((N + 1) / (DF + 1)) + 1)` (`ranking.cpp`).
- **Benchmark Recording** – Automatically logs search latency to `data/benchmark/search_performance.csv` and term frequencies to `data/benchmark/wordfrequency.csv` (`benchmark_rec.cpp`).

### Python Scripts

- **Document Statistics** – Counts documents, total words, average words per document, and unique words in `data/docs/*.txt` and writes `data/benchmark/stats.csv` (`python/stats.py`).
- **Visualization** – Generates Search Performance, Document Statistics, and Word Frequency charts (`python/visualize.py`).
- **Runner Script** – Runs statistics collection followed by chart display (`python/main.py`).

### Desktop App Frontend (`desktop_app/`)

- **Search Tab** – Sends queries directly to the compiled C++ executable, shows exact matches or suggestions in TF-IDF order, displays timing, and previews matched documents.
- **Analytics & Charts Tab** – Embeds the Search Performance, Document Statistics, and Word Frequency Matplotlib charts directly inside the window and can trigger `python/stats.py`.
- **Documents Tab** – Lists files in `data/docs/`, marks which `.txt` files are indexed vs. ignored, and previews file contents.
- **Raw Console Log Tab** – Displays the direct `stdin`/`stdout` communication with the unmodified C++ binary.

## Technologies

| Technology | Purpose |
| ---------- | ------- |
| C++17 | Core search engine, indexing, ranking, and CSV benchmarking |
| Python 3.14 | Desktop frontend, document statistics, and data visualization |
| Tkinter / `ttk` | Native desktop app interface (Python standard library) |
| Matplotlib | Embedded charts in the desktop app and standalone plots |
| Git | Version control |

## Project Structure

```text
mini-search-engine/
│
├── include/                    # C++ header files
│   ├── benchmark_rec.h
│   ├── document.h
│   ├── filereader.h
│   ├── inverted_text.h
│   ├── search_ranking.h
│   ├── tokenizer.h
│   └── include.sln
│
├── src/                        # C++ source files & Visual Studio solution
│   ├── main.cpp
│   ├── benchmark_rec.cpp
│   ├── document.cpp
│   ├── filereader.cpp
│   ├── inverted_text.cpp
│   ├── ranking.cpp
│   ├── tokenize.cpp
│   └── src.sln
│
├── python/                     # Standalone Python stats & visualization scripts
│   ├── main.py
│   ├── stats.py
│   └── visualize.py
│
├── desktop_app/                # Desktop frontend (does not modify C++/Python core)
│   ├── __init__.py
│   ├── app.py                  # Main Tkinter GUI window
│   ├── engine_client.py        # Manages src.exe subprocess & stdin/stdout
│   ├── parser.py               # Parses raw stdout from src.exe
│   └── data_loader.py          # Reads CSVs, docs, and runs python/stats.py
│
├── data/
│   ├── benchmark/              # search_performance.csv, stats.csv, wordfrequency.csv
│   └── docs/                   # Input .txt documents (other extensions are ignored)
│
├── README.md
├── LICENSE
└── .gitignore
```

## Getting Started

### Prerequisites

- Windows with Visual Studio 2022 (C++ Desktop Development) **or** a C++17 compiler (`g++`)
- Python 3.14 (includes `tkinter`)
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/lyheng07/mini-search-engine.git
cd mini-search-engine
```

### 2. Install Python Dependencies

For the **desktop app**:

```bash
pip install matplotlib
```

If you also want to run the standalone `python/visualize.py` / `python/main.py` scripts directly, install `pandas` as well:

```bash
pip install matplotlib pandas
```

### 3. Build the C++ Search Engine

**Option A — Visual Studio 2022 (recommended):**

1. Open `src/src.sln` in Visual Studio 2022.
2. Select `x64` (`Debug` or `Release`).
3. Build the solution (`Ctrl+Shift+B`). This outputs `src/x64/Debug/src.exe` or `src/x64/Release/src.exe`.

**Option B — MinGW / `g++`:**

Run from the project root:

```bash
g++ -std=c++17 -Iinclude src/*.cpp -o src/search_engine.exe
```

### 4. Run the Desktop App

From the project root:

```bash
python -m desktop_app.app
```

The app automatically detects your compiled executable (`src/x64/Release/src.exe`, `src/x64/Debug/src.exe`, or `src/search_engine.exe`). You can also choose a different `.exe` using **Browse .exe...**.

> **Note:** `src/main.cpp` locates `data/docs` and `data/benchmark` using `fs::current_path().parent_path()`. The desktop app automatically runs the executable with its working directory set to `src/` so those paths resolve correctly.

### 5. Run the Standalone Python Scripts (Optional)

To regenerate `data/benchmark/stats.csv` and open the standalone Matplotlib window:

```bash
cd python
python main.py
```

## Search Ranking

**TF-IDF (Term Frequency–Inverse Document Frequency)**

Implemented in `src/ranking.cpp`, documents are scored and sorted in descending order using:

- **TF** – Number of times the term appears in the document.
- **DF** – Number of documents containing the term.
- **IDF** – `ln((total_docs + 1) / (DF + 1)) + 1`
- **Score** – `TF * IDF`

**BM25 (Best Matching 25)** is planned for a future update.

## Performance Evaluation

Benchmark data is stored in `data/benchmark/`:

- `search_performance.csv` – Query word count and C++ search time in milliseconds.
- `wordfrequency.csv` – Recorded term frequencies from searches.
- `stats.csv` – Corpus statistics generated by `python/stats.py`.

## Roadmap

- [x] Basic tokenizer
- [x] Basic inverted index
- [x] Document loading and management (`.txt` filtering)
- [x] Keyword search with partial-match suggestions
- [x] TF-IDF ranking
- [x] Benchmarking and visualization
- [x] Desktop app frontend (Tkinter + embedded Matplotlib)
- [ ] BM25 ranking
- [ ] Unit testing and optimization

## Learning Objectives

This project is intended to explore:

- Data structures and algorithms.
- Hash tables and inverted indexing.
- Information retrieval.
- Search ranking algorithms.
- Algorithm complexity and performance optimization.
- C++ and Python integration.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

**Note:** This project is under active development. Features and implementation details may change as development progresses.
