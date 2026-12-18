import matplotlib.pyplot as plt
import pandas as pd

def plot_time(direction):
    data = pd.read_csv(r"search_performance.csv")

    avg_data = data.groupby("Words", as_index = False)["SearchTime"].mean()
    w_num = avg_data["Words"].astype(str)
    time = avg_data["SearchTime"]


    direction.barh(w_num,time)

    direction.set_ylabel("Number of Words")
    direction.set_xlabel("Average time used to search (milliseconds)")
    direction.set_title("Search Performance")

def plot_tf(direction):
    data = pd.read_csv(r"wordfrequency.csv")

    term = data["Word"]
    freq = data["Frequency"]

    direction.bar(term,freq)

    direction.set_xlabel("Term")
    direction.set_ylabel("Frequency")
    direction.set_title("Word Frequency")
    

if __name__ == "__main__":
    fig, (left,right) = plt.subplots(1,2,figsize = (11,4))
    """
    subplots[
        [left,right]
    ]
    if 2x2
    fig,(leftup,rightup),(leftdown,rightdown) =plt.subplots(2,2)
    subplots[
        [leftup,rightup]
        [leftdown,rightdown]
    ]
    """
    plot_time(left)
    plot_tf(right)

    plt.tight_layout()
    plt.show()