"""Tkinter desktop frontend for the Mini Search Engine project."""

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from .data_loader import (
    list_documents,
    load_document_stats,
    load_search_performance,
    load_word_frequency,
    read_document_text,
    run_existing_stats_script,
)
from .engine_client import (
    SearchEngineClient,
    find_engine_executable,
    find_project_root,
)
from .parser import SearchResponse

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


class MiniSearchEngineApp:
    """Main desktop application window."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.project_root = find_project_root()
        self.client = SearchEngineClient(
            project_root=self.project_root,
            executable_path=find_engine_executable(self.project_root),
        )
        self.is_busy = False
        self.chart_canvas = None
        self.chart_figure = None

        self._configure_window()
        self._configure_styles()
        self._build_layout()
        self._refresh_documents_table()
        self._refresh_charts()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Auto-start the C++ engine shortly after the window opens.
        if self.client.executable_path:
            self.root.after(150, self._start_engine_async)
        else:
            self._set_engine_status("Executable Not Found", "#b91c1c")
            self._append_log(
                "No compiled src.exe found. Build src/src.sln or click 'Browse .exe...'.\n"
            )

    def _configure_window(self) -> None:
        self.root.title("Mini Search Engine - Desktop App")
        self.root.geometry("1120x720")
        self.root.minsize(900, 580)
        self.root.configure(bg="#f4f6f8")

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        base_font = ("Segoe UI", 10)
        bold_font = ("Segoe UI", 10, "bold")
        title_font = ("Segoe UI", 15, "bold")

        style.configure(".", font=base_font, background="#f4f6f8", foreground="#1f2937")
        style.configure("TFrame", background="#f4f6f8")
        style.configure("Card.TFrame", background="#ffffff", relief="solid", borderwidth=1)
        style.configure("Header.TFrame", background="#1e293b")
        style.configure("HeaderTitle.TLabel", font=title_font, background="#1e293b", foreground="#ffffff")
        style.configure("HeaderSub.TLabel", font=("Segoe UI", 9), background="#1e293b", foreground="#cbd5e1")
        style.configure("CardTitle.TLabel", font=bold_font, background="#ffffff", foreground="#111827")
        style.configure("CardBody.TLabel", background="#ffffff", foreground="#374151")
        style.configure("Accent.TButton", font=bold_font, padding=(12, 6))
        style.configure("TButton", padding=(10, 5))
        style.configure("TNotebook", background="#f4f6f8", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 7), font=("Segoe UI", 10, "bold"))
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#ffffff"), ("!selected", "#e2e8f0")],
            foreground=[("selected", "#0f172a"), ("!selected", "#475569")],
        )
        style.configure("Treeview", rowheight=26, background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=bold_font)

    def _build_layout(self) -> None:
        self._build_header()
        self._build_exe_bar()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        self.search_tab = ttk.Frame(self.notebook)
        self.charts_tab = ttk.Frame(self.notebook)
        self.docs_tab = ttk.Frame(self.notebook)
        self.log_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.search_tab, text="Search")
        self.notebook.add(self.charts_tab, text="Analytics & Charts")
        self.notebook.add(self.docs_tab, text="Documents")
        self.notebook.add(self.log_tab, text="Raw Console Log")

        self._build_search_tab()
        self._build_charts_tab()
        self._build_docs_tab()
        self._build_log_tab()

        self.status_bar_var = tk.StringVar(value=f"Project root: {self.project_root}")
        status_bar = ttk.Label(
            self.root,
            textvariable=self.status_bar_var,
            anchor="w",
            padding=(14, 4),
            background="#e2e8f0",
            foreground="#334155",
            font=("Segoe UI", 9),
        )
        status_bar.pack(fill="x", side="bottom")

    def _build_header(self) -> None:
        header = ttk.Frame(self.root, style="Header.TFrame", padding=(16, 12))
        header.pack(fill="x")

        left = ttk.Frame(header, style="Header.TFrame")
        left.pack(side="left", fill="x", expand=True)

        ttk.Label(left, text="Mini Search Engine", style="HeaderTitle.TLabel").pack(anchor="w")
        ttk.Label(
            left,
            text="Desktop frontend connected directly to your unmodified C++ engine and Python scripts",
            style="HeaderSub.TLabel",
        ).pack(anchor="w")

        self.engine_status_label = tk.Label(
            header,
            text="Stopped",
            font=("Segoe UI", 9, "bold"),
            fg="#ffffff",
            bg="#64748b",
            padx=12,
            pady=4,
        )
        self.engine_status_label.pack(side="right", padx=(12, 0))

    def _build_exe_bar(self) -> None:
        bar = ttk.Frame(self.root, padding=(14, 8))
        bar.pack(fill="x")

        ttk.Label(bar, text="C++ Executable:").pack(side="left")

        initial_exe = str(self.client.executable_path) if self.client.executable_path else ""
        self.exe_path_var = tk.StringVar(value=initial_exe)
        exe_entry = ttk.Entry(bar, textvariable=self.exe_path_var)
        exe_entry.pack(side="left", fill="x", expand=True, padx=8)

        ttk.Button(bar, text="Browse .exe...", command=self._browse_executable).pack(side="left", padx=2)
        self.start_btn = ttk.Button(bar, text="Start / Restart", command=self._start_engine_async)
        self.start_btn.pack(side="left", padx=2)
        self.stop_btn = ttk.Button(bar, text="Stop", command=self._stop_engine)
        self.stop_btn.pack(side="left", padx=2)

    def _build_search_tab(self) -> None:
        container = ttk.Frame(self.search_tab, padding=12)
        container.pack(fill="both", expand=True)

        # Query input row
        query_card = ttk.Frame(container, style="Card.TFrame", padding=12)
        query_card.pack(fill="x", pady=(0, 10))

        ttk.Label(query_card, text="Search Query", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 6))

        input_row = ttk.Frame(query_card, style="Card.TFrame")
        input_row.configure(relief="flat", borderwidth=0)
        input_row.pack(fill="x")

        self.query_var = tk.StringVar()
        self.query_entry = ttk.Entry(input_row, textvariable=self.query_var, font=("Segoe UI", 11))
        self.query_entry.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        self.query_entry.bind("<Return>", lambda _event: self._run_search_async())

        self.search_btn = ttk.Button(
            input_row,
            text="Search",
            style="Accent.TButton",
            command=self._run_search_async,
        )
        self.search_btn.pack(side="left")

        # Result summary banner
        meta_row = ttk.Frame(container)
        meta_row.pack(fill="x", pady=(0, 8))

        self.result_summary_var = tk.StringVar(value="Enter a word or phrase and press Search.")
        self.result_summary_label = ttk.Label(
            meta_row,
            textvariable=self.result_summary_var,
            font=("Segoe UI", 10, "bold"),
            foreground="#334155",
        )
        self.result_summary_label.pack(side="left")

        self.timing_var = tk.StringVar(value="")
        ttk.Label(
            meta_row,
            textvariable=self.timing_var,
            font=("Segoe UI", 9),
            foreground="#475569",
        ).pack(side="right")

        # Split view: results table (left) + document preview (right)
        paned = ttk.PanedWindow(container, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left_frame = ttk.Frame(paned, style="Card.TFrame", padding=8)
        right_frame = ttk.Frame(paned, style="Card.TFrame", padding=8)
        paned.add(left_frame, weight=3)
        paned.add(right_frame, weight=2)

        ttk.Label(left_frame, text="Ranked Results (TF-IDF order)", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 6)
        )

        columns = ("word", "rank", "document")
        self.results_tree = ttk.Treeview(left_frame, columns=columns, show="headings", selectmode="browse")
        self.results_tree.heading("word", text="Term")
        self.results_tree.heading("rank", text="Rank")
        self.results_tree.heading("document", text="Document Name")
        self.results_tree.column("word", width=150, anchor="w")
        self.results_tree.column("rank", width=60, anchor="center")
        self.results_tree.column("document", width=260, anchor="w")

        tree_scroll = ttk.Scrollbar(left_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=tree_scroll.set)
        self.results_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        self.results_tree.bind("<<TreeviewSelect>>", self._on_result_selected)

        ttk.Label(right_frame, text="Document Preview", style="CardTitle.TLabel").pack(
            anchor="w", pady=(0, 6)
        )
        self.search_preview_name_var = tk.StringVar(value="Select a result row to preview its file.")
        ttk.Label(
            right_frame,
            textvariable=self.search_preview_name_var,
            style="CardBody.TLabel",
            font=("Segoe UI", 9, "italic"),
        ).pack(anchor="w", pady=(0, 4))

        self.search_preview_text = scrolledtext.ScrolledText(
            right_frame,
            wrap="word",
            font=("Consolas", 10),
            bg="#f8fafc",
            fg="#0f172a",
            state="disabled",
            relief="flat",
        )
        self.search_preview_text.pack(fill="both", expand=True)

        # Save-status footer inside Search tab
        self.csv_status_var = tk.StringVar(value="Benchmark CSV status: waiting for first query.")
        ttk.Label(
            container,
            textvariable=self.csv_status_var,
            font=("Segoe UI", 9),
            foreground="#64748b",
        ).pack(anchor="w", pady=(8, 0))

    def _build_charts_tab(self) -> None:
        container = ttk.Frame(self.charts_tab, padding=12)
        container.pack(fill="both", expand=True)

        toolbar = ttk.Frame(container)
        toolbar.pack(fill="x", pady=(0, 10))

        ttk.Button(
            toolbar,
            text="Run python/stats.py & Refresh",
            style="Accent.TButton",
            command=self._run_stats_async,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            toolbar,
            text="Reload Charts from CSV",
            command=self._refresh_charts,
        ).pack(side="left")

        self.charts_status_var = tk.StringVar(
            value="Reading data/benchmark/search_performance.csv, stats.csv, and wordfrequency.csv"
        )
        ttk.Label(
            toolbar,
            textvariable=self.charts_status_var,
            font=("Segoe UI", 9),
            foreground="#475569",
        ).pack(side="right")

        self.charts_frame = ttk.Frame(container, style="Card.TFrame", padding=8)
        self.charts_frame.pack(fill="both", expand=True)

        if not HAS_MATPLOTLIB:
            ttk.Label(
                self.charts_frame,
                text="Matplotlib is not installed. Run 'pip install matplotlib' to display charts.",
                style="CardBody.TLabel",
            ).pack(expand=True)
            return

        self.chart_figure = Figure(figsize=(10.5, 4.8), dpi=100, facecolor="#ffffff")
        self.chart_canvas = FigureCanvasTkAgg(self.chart_figure, master=self.charts_frame)
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)

    def _build_docs_tab(self) -> None:
        container = ttk.Frame(self.docs_tab, padding=12)
        container.pack(fill="both", expand=True)

        top_bar = ttk.Frame(container)
        top_bar.pack(fill="x", pady=(0, 8))

        ttk.Label(
            top_bar,
            text="Files in data/docs (the C++ engine only indexes .txt files)",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        ttk.Button(top_bar, text="Refresh List", command=self._refresh_documents_table).pack(side="right")

        paned = ttk.PanedWindow(container, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left_frame = ttk.Frame(paned, style="Card.TFrame", padding=8)
        right_frame = ttk.Frame(paned, style="Card.TFrame", padding=8)
        paned.add(left_frame, weight=2)
        paned.add(right_frame, weight=2)

        columns = ("name", "status", "words", "size")
        self.docs_tree = ttk.Treeview(left_frame, columns=columns, show="headings", selectmode="browse")
        self.docs_tree.heading("name", text="Filename")
        self.docs_tree.heading("status", text="Engine Status")
        self.docs_tree.heading("words", text="Words")
        self.docs_tree.heading("size", text="Bytes")
        self.docs_tree.column("name", width=190, anchor="w")
        self.docs_tree.column("status", width=120, anchor="center")
        self.docs_tree.column("words", width=70, anchor="e")
        self.docs_tree.column("size", width=70, anchor="e")

        docs_scroll = ttk.Scrollbar(left_frame, orient="vertical", command=self.docs_tree.yview)
        self.docs_tree.configure(yscrollcommand=docs_scroll.set)
        self.docs_tree.pack(side="left", fill="both", expand=True)
        docs_scroll.pack(side="right", fill="y")
        self.docs_tree.bind("<<TreeviewSelect>>", self._on_doc_selected)

        ttk.Label(right_frame, text="File Contents", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 6))
        self.doc_preview_text = scrolledtext.ScrolledText(
            right_frame,
            wrap="word",
            font=("Consolas", 10),
            bg="#f8fafc",
            fg="#0f172a",
            state="disabled",
            relief="flat",
        )
        self.doc_preview_text.pack(fill="both", expand=True)

    def _build_log_tab(self) -> None:
        container = ttk.Frame(self.log_tab, padding=12)
        container.pack(fill="both", expand=True)

        top_bar = ttk.Frame(container)
        top_bar.pack(fill="x", pady=(0, 8))

        ttk.Label(
            top_bar,
            text="Direct stdin/stdout communication log with the C++ executable",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        ttk.Button(top_bar, text="Clear Log", command=self._clear_log).pack(side="right")

        self.log_text = scrolledtext.ScrolledText(
            container,
            wrap="word",
            font=("Consolas", 9),
            bg="#0f172a",
            fg="#e2e8f0",
            insertbackground="#ffffff",
            state="disabled",
        )
        self.log_text.pack(fill="both", expand=True)

    def _set_engine_status(self, text: str, color: str) -> None:
        self.engine_status_label.configure(text=text, bg=color)

    def _append_log(self, message: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _set_text_widget(self, widget: scrolledtext.ScrolledText, content: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _browse_executable(self) -> None:
        selected = filedialog.askopenfilename(
            title="Select compiled C++ search engine executable",
            initialdir=str(self.project_root),
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")],
        )
        if selected:
            self.exe_path_var.set(selected)
            self.client.executable_path = Path(selected)
            self._append_log(f"[UI] Selected executable: {selected}\n")

    def _start_engine_async(self) -> None:
        raw_path = self.exe_path_var.get().strip()
        if not raw_path:
            messagebox.showwarning("Executable Missing", "Please select your compiled src.exe first.")
            return

        self.client.executable_path = Path(raw_path)
        self._set_engine_status("Starting...", "#d97706")
        self.status_bar_var.set("Starting C++ search engine...")

        def worker() -> None:
            try:
                startup_lines = self.client.start()
                self.root.after(0, lambda: self._on_engine_started(startup_lines))
            except Exception as exc:
                error_msg = str(exc)
                self.root.after(0, lambda: self._on_engine_error(error_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_engine_started(self, startup_lines: list[str]) -> None:
        self._set_engine_status("Connected", "#15803d")
        self.status_bar_var.set(f"Connected to {self.client.executable_path}")
        self._append_log(f"[ENGINE] Started: {self.client.executable_path}\n")
        for line in startup_lines:
            self._append_log(f"[STDOUT] {line}\n")

    def _on_engine_error(self, error_msg: str) -> None:
        self._set_engine_status("Error", "#b91c1c")
        self.status_bar_var.set(f"Engine error: {error_msg}")
        self._append_log(f"[ERROR] {error_msg}\n")
        messagebox.showerror("Engine Error", error_msg)

    def _stop_engine(self) -> None:
        self.client.stop()
        self._set_engine_status("Stopped", "#64748b")
        self.status_bar_var.set("Engine stopped.")
        self._append_log("[ENGINE] Process stopped.\n")

    def _run_search_async(self) -> None:
        if self.is_busy:
            return
        query = self.query_var.get().strip()
        if not query:
            self.result_summary_var.set("Please type a word or phrase to search.")
            return
        if not self.client.is_running():
            messagebox.showinfo(
                "Engine Not Running",
                "Click 'Start / Restart' first to launch the C++ search engine.",
            )
            return

        self.is_busy = True
        self.search_btn.configure(state="disabled")
        self.status_bar_var.set(f"Searching for '{query}'...")
        self._append_log(f"[STDIN] {query}\n")

        def worker() -> None:
            try:
                response = self.client.search(query)
                self.root.after(0, lambda: self._on_search_complete(response))
            except Exception as exc:
                error_msg = str(exc)
                self.root.after(0, lambda: self._on_search_error(error_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_search_complete(self, response: SearchResponse) -> None:
        self.is_busy = False
        self.search_btn.configure(state="normal")

        for line in response.raw_lines:
            self._append_log(f"[STDOUT] {line}\n")

        # Clear previous rows.
        for item_id in self.results_tree.get_children():
            self.results_tree.delete(item_id)

        if response.status == "exact":
            self.result_summary_label.configure(foreground="#15803d")
        elif response.status == "suggestion":
            self.result_summary_label.configure(foreground="#b45309")
        else:
            self.result_summary_label.configure(foreground="#b91c1c")

        self.result_summary_var.set(response.message)

        timing_parts = []
        if response.cpp_elapsed_ms is not None:
            timing_parts.append(f"C++ search time: {response.cpp_elapsed_ms:.3f} ms")
        if response.ui_elapsed_ms is not None:
            timing_parts.append(f"Round-trip: {response.ui_elapsed_ms:.1f} ms")
        self.timing_var.set("  |  ".join(timing_parts))

        for group in response.groups:
            for rank, doc_name in enumerate(group.documents, start=1):
                self.results_tree.insert("", "end", values=(group.word, rank, doc_name))

        csv_note = (
            f"plot_time: {response.plot_time_status or 'n/a'}  |  "
            f"plot_wordfreq: {response.plot_tf_status or 'n/a'}"
        )
        self.csv_status_var.set(csv_note)
        self.status_bar_var.set(f"Finished search for '{response.query}'.")

        # Auto-select the first row for immediate preview.
        children = self.results_tree.get_children()
        if children:
            self.results_tree.selection_set(children[0])
            self._on_result_selected(None)
        else:
            self.search_preview_name_var.set("No document to preview.")
            self._set_text_widget(self.search_preview_text, "")

        # Refresh charts so the new search_performance.csv and wordfrequency.csv show up.
        self._refresh_charts()

    def _on_search_error(self, error_msg: str) -> None:
        self.is_busy = False
        self.search_btn.configure(state="normal")
        self._set_engine_status("Error", "#b91c1c")
        self.status_bar_var.set(f"Search failed: {error_msg}")
        self._append_log(f"[ERROR] {error_msg}\n")
        messagebox.showerror("Search Error", error_msg)

    def _on_result_selected(self, _event) -> None:
        selected = self.results_tree.selection()
        if not selected:
            return
        values = self.results_tree.item(selected[0], "values")
        if len(values) < 3:
            return
        doc_name = values[2]
        self.search_preview_name_var.set(f"data/docs/{doc_name}")
        self._set_text_widget(
            self.search_preview_text,
            read_document_text(self.project_root, doc_name),
        )

    def _refresh_documents_table(self) -> None:
        for item_id in self.docs_tree.get_children():
            self.docs_tree.delete(item_id)

        for doc in list_documents(self.project_root):
            status_text = "Indexed (.txt)" if doc.indexed else f"Ignored ({doc.extension})"
            self.docs_tree.insert("", "end", values=(doc.name, status_text, doc.word_count, doc.size_bytes))

    def _on_doc_selected(self, _event) -> None:
        selected = self.docs_tree.selection()
        if not selected:
            return
        values = self.docs_tree.item(selected[0], "values")
        if not values:
            return
        doc_name = values[0]
        self._set_text_widget(
            self.doc_preview_text,
            read_document_text(self.project_root, doc_name),
        )

    def _run_stats_async(self) -> None:
        self.charts_status_var.set("Running python/stats.py...")

        def worker() -> None:
            try:
                msg = run_existing_stats_script(self.project_root)
                self.root.after(0, lambda: self._on_stats_complete(msg))
            except Exception as exc:
                error_msg = str(exc)
                self.root.after(0, lambda: self._on_stats_error(error_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_stats_complete(self, msg: str) -> None:
        self._append_log(f"[PYTHON] {msg}\n")
        self.charts_status_var.set(msg)
        self._refresh_charts()

    def _on_stats_error(self, error_msg: str) -> None:
        self._append_log(f"[ERROR] {error_msg}\n")
        self.charts_status_var.set(f"Stats error: {error_msg}")
        messagebox.showerror("Stats Error", error_msg)

    def _refresh_charts(self) -> None:
        if not HAS_MATPLOTLIB or self.chart_figure is None or self.chart_canvas is None:
            return

        self.chart_figure.clear()
        ax_left, ax_mid, ax_right = self.chart_figure.subplots(1, 3)

        # 1. Search Performance (matches python/visualize.py)
        perf_data = load_search_performance(self.project_root)
        if perf_data:
            labels = [item[0] for item in perf_data]
            times = [item[1] for item in perf_data]
            ax_left.barh(labels, times, color="#2563eb")
            ax_left.set_ylabel("Number of Words")
            ax_left.set_xlabel("Avg Search Time (ms)")
        else:
            ax_left.text(0.5, 0.5, "No performance data", ha="center", va="center")
        ax_left.set_title("Search Performance", fontsize=11, fontweight="bold")

        # 2. Document Statistics (matches python/visualize.py)
        stats_data = load_document_stats(self.project_root)
        if stats_data:
            metrics = [item[0].replace(" ", "\n") for item in stats_data]
            values = [item[1] for item in stats_data]
            ax_mid.bar(metrics, values, color="#0d9488")
            ax_mid.set_xlabel("Metric")
            ax_mid.set_ylabel("Value")
            ax_mid.tick_params(axis="x", labelsize=8)
        else:
            ax_mid.text(0.5, 0.5, "No stats data", ha="center", va="center")
        ax_mid.set_title("Document Statistics", fontsize=11, fontweight="bold")

        # 3. Word Frequency (matches python/visualize.py)
        tf_data = load_word_frequency(self.project_root, limit=12)
        if tf_data:
            words = [item[0] for item in tf_data]
            freqs = [item[1] for item in tf_data]
            ax_right.bar(words, freqs, color="#7c3aed")
            ax_right.set_xlabel("Term")
            ax_right.set_ylabel("Frequency")
            ax_right.tick_params(axis="x", rotation=40, labelsize=8)
        else:
            ax_right.text(0.5, 0.5, "No word frequency data", ha="center", va="center")
        ax_right.set_title("Word Frequency", fontsize=11, fontweight="bold")

        self.chart_figure.tight_layout(pad=2.0)
        self.chart_canvas.draw_idle()

    def _on_close(self) -> None:
        self.client.stop()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    MiniSearchEngineApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
