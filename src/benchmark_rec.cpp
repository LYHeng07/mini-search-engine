#include "benchmark_rec.h"
#include "search_ranking.h"
#include <fstream>

using namespace std;

string Record::plot_time(const int& word_size, const double& time) {
	ofstream f(R"(C:\Users\user\Important\mini-search-engine\data\benchmark\search_performance.csv)", ios::app | ios::ate);
	if (!f.is_open()) {
		return "CSV FILE CAN'T OPEN";
	}
	f.seekp(0, ios::end);
	if (f.tellp() == 0) {
		f << "Words,SearchTime\n";
	}
	
	f << word_size << "," << time << endl;
	f.close();
	return "Plot time file successfully saved";
}

string Record::plot_wordfreq(unordered_map<string, int> termfreq) {
	ofstream f(R"(C:\Users\user\Important\mini-search-engine\data\benchmark\wordfrequency.csv)");
	if (!f.is_open()) {
		return "CSV FILE CAN'T OPEN";
	}
	f << "Word,Frequency\n";
	for (const auto& tf:termfreq) {
		f << tf.first << "," << tf.second << endl;
	}
	f.close();
	return "Plot word frequency file successfully saved";
}