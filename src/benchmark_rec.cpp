#include "benchmark_rec.h"
#include <fstream>

using namespace std;

string Record::plot_time(const int& word_size, const double& time) {
	ofstream f(R"(search_performance.csv)", ios::app);
	if (!f.is_open()) {
		return "CSV FILE CAN'T OPEN";
	}
	else {
		f << word_size << "," << time << endl;
		return "Plot time file successfully saved";
	}
	f.close();
}