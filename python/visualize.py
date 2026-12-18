import matplotlib.pyplot as plt
import pandas as pd

def plot_time():
    data = pd.read_csv(r"search_performance.csv")

    avg_data = data.groupby("Words", as_index = False)["SearchTime"].mean()
    w_num = avg_data["Words"].astype(str)
    time = avg_data["SearchTime"]


    plt.barh(w_num,time)

    plt.ylabel("Number of Words")
    plt.xlabel("Average time used to search (milliseconds)")
    plt.title("Search Performance")
    plt.tight_layout()

    plt.show()


if __name__ == "__main__":
    plot_time()