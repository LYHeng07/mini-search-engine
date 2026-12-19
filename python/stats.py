from pathlib import Path
import csv

def statistic():
    base_dir = Path(__file__).resolve().parent.parent
    doc_dir = base_dir/ "data" / "docs"
    stat_dir  = base_dir/"data"/ "benchmark"

    total_doc = 0
    total_words = 0
    unique_word = set()
    avg_word = 0

    for file in doc_dir.glob("*.txt"):
        total_doc += 1
        with open(file,"r",encoding="utf-8") as f:
            content = f.read().lower().split()
            total_words += len(content)
            for word in content:
                unique_word.add(word)

    if total_doc > 0:
        avg_word = "%.1f"%(total_words / total_doc)
    else:
        avg_word = 0

    stat_dir.mkdir(parents=True, exist_ok=True)
    output = stat_dir/"stats.csv"

    with open(output, "w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow(["Metric","Value"])
        writer.writerow(["total document",total_doc])
        writer.writerow(["total word",total_words])
        writer.writerow(["average word",avg_word])
        writer.writerow(["unique word",len(unique_word)])
        