#include "benchmark_rec.h"
#include "search_ranking.h"
#include <fstream>

using namespace std;

static string csv_escape(const string& field) {
	if (field.find_first_of(",\"\n\r") == string::npos) {
		return field;
	}
	string out = "\"";
	for (char c : field) {
		if (c == '"') {
			out += "\"\"";
		}
		else {
			out += c;
		}
	}
	out += "\"";
	return out;
}

string Record::plot_time(const int& word_size, const double& time, const std::string& path) {
	string filepath = path + "/search_performance.csv";
	ofstream f(filepath, ios::app | ios::ate);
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

string Record::plot_wordfreq(unordered_map<string, int> termfreq, const std::string& path) {
	string filepath = path + "/wordfrequency.csv";
	ofstream f(filepath);
	if (!f.is_open()) {
		return "CSV FILE CAN'T OPEN";
	}
	f << "Word,Frequency\n";
	for (const auto& tf:termfreq) {
		if (!tf.first.empty() && tf.first.back() == ',') {
			f << tf.first << tf.second << endl;
		}
		else {
			f << csv_escape(tf.first) << "," << tf.second << endl;
		}
	}
	f.close();
	return "Plot word frequency file successfully saved";
}