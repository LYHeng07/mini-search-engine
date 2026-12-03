# Mini Search Engine

A lightweight search engine built with **C++ and Python**, designed to explore fundamental information retrieval techniques, data structures, and search algorithms.

The project aims to implement a basic document search system from scratch, focusing on efficient indexing, keyword retrieval, and relevance-based ranking.

## Features

### Core Search Engine (C++)

- **Tokenization** – Splits text into individual words and normalizes them.
- **Inverted Index** – Maps terms to the documents in which they appear.
- **Keyword Search** – Retrieves documents containing the query terms.
- **TF-IDF Ranking** – Ranks documents based on term importance.
- **BM25 Ranking** – Implements a probabilistic ranking function for relevance scoring.

### Python Integration

- Search engine interface.
- Benchmarking and performance evaluation.
- Data visualization for search performance and ranking results.

## Technologies

| Technology | Purpose                                      |
| ---------- | -------------------------------------------- |
| C++17      | Core search engine and algorithms            |
| Python     | Integration, benchmarking, and visualization |
| Streamlit  | Web-based user interface                     |
| Git        | Version control                              |

## Project Structure

```text
mini-search-engine/
│
├── cpp/
│   ├── include/
│   ├── src/
│   └── SearchEngine.sln
│
├── python/
│   ├── app.py
│   ├── engine_bridge.py
│   ├── benchmark.py
│   └── visualize.py
│
├── data/
│   └── documents/
│
├── index/
├── benchmarks/
├── tests/
│
├── README.md
├── LICENSE
├── .gitignore
└── requirements.txt
```

## Getting Started

### Prerequisites

- Visual Studio 2022 with C++ development tools
- Python 3.14
- Git

### Installation

1. Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/mini-search-engine.git
```

2. Navigate to the project directory:

```bash
cd mini-search-engine
```

3. Open the C++ solution file in Visual Studio 2022:

```text
cpp/SearchEngine.sln
```

4. Build and run the C++ project.

### Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Search Ranking

The project explores two ranking algorithms:

**TF-IDF (Term Frequency-Inverse Document Frequency)**

Measures the importance of a term within a document relative to the entire document collection.

**BM25 (Best Matching 25)**

A probabilistic ranking algorithm that improves relevance scoring by considering term frequency, document length, and collection statistics.

## Performance Evaluation

Benchmarking will be used to evaluate:

- Index construction time.
- Search response time.
- Memory usage.
- Performance across different document collection sizes.
- Ranking performance.

## Roadmap

- [x] Basic tokenizer
- [x] Basic inverted index
- [ ] Document loading and management
- [ ] Keyword search
- [ ] TF-IDF ranking
- [ ] BM25 ranking
- [ ] Python integration
- [ ] Web-based search interface
- [ ] Benchmarking and visualization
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
