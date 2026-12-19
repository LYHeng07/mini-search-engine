import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

def plot_time(direction,path):
    dir = path/"search_performance.csv"
    data = pd.read_csv(dir)

    avg_data = data.groupby("Words", as_index = False)["SearchTime"].mean()
    w_num = avg_data["Words"].astype(str)
    time = avg_data["SearchTime"]


    direction.barh(w_num,time)

    direction.set_ylabel("Number of Words")
    direction.set_xlabel("Average time used to search (milliseconds)")
    direction.set_title("Search Performance")

def plot_tf(direction,path):
    dir = path/"wordfrequency.csv"
    data = pd.read_csv(dir)

    term = data["Word"]
    freq = data["Frequency"]

    direction.bar(term,freq)

    direction.set_xlabel("Term")
    direction.set_ylabel("Frequency")
    direction.set_title("Word Frequency")


def plot_stats(direction,path):
    dir = path/"stats.csv"
    data = pd.read_csv(dir)

    metric = data["Metric"].str.replace(" ","\n")
    value = data["Value"]

    direction.bar(metric,value)

    direction.set_xlabel("Matric")
    direction.set_ylabel("Value")
    direction.set_title("Document statistics")
    

def plot_chart():
    dir = Path(__file__).resolve().parent.parent
    dt_input = dir/"data"/"benchmark"
    fig, (left,middle,right) = plt.subplots(1,3,figsize = (11,6))

    plot_time(left,dt_input)
    plot_tf(right,dt_input)
    plot_stats(middle,dt_input)

    plt.tight_layout()
    plt.show()