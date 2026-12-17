import matplotlib.pyplot as plt
import pandas as pd

def plot_time():
    data = pd.read_csv(r"C:\Users\user\Important\mini-search-engine\data\benchmark\search_performance.csv")
    w_num = data["Words"].astype(str)
    time = data["SearchTime"]

    plt.barh(w_num,time)

    plt.ylabel("Number of Words")
    plt.xlabel("Total time used to search (milliseconds)")
    plt.title("Search Performance")
    plt.tight_layout()

    plt.show()

if __name__ == "__main__":
    plot_time()