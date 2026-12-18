/*
rank the result by term frequency in file
Eg : File 1 : C++ programming
	 File 2 : C++ is programming language. C++ very fast
Search : C++
Result : File 2
		 File 1
(because file 2 have more 'C++'
*/
#include <vector>
#include <string>
#include <unordered_map>
#include "search_ranking.h"
#include <cmath>
#include <algorithm>
#include <utility>
#include "inverted_text.h"
#include <unordered_set>
using namespace std;

/*
TF - Term Frequecy
DF - Document Frequency
IDF - Inverse Document Frequency Frequency
formula : ln( (total_doc + 1) / (DF + 1) ) + 1
TF-IDF/TFIDF = TF * IDF
*/

unordered_map<string, int> rankalgo::getTF() const {
	return termfreq;
}


int rankalgo::CalTF(const string& term, const vector<string>& context) {
	int tf = 0;
	for (const auto& p : context) {
		if (term == p) {
			tf++;
		}
	}
	return tf;
}

double rankalgo::CalIDF(const int& df, const int& size) {
	double idf = 0;
	idf = log((size + 1.0) / (df + 1.0)) + 1.0; // formula to find inverse document frequency
	return idf;
}

vector<pair<string, double>> rankalgo::TF_IDF(const vector<string>& term, const unordered_map<string, vector<string>>& doc, const unordered_map<string,vector<int>>& map) {
	tf_idf.clear();
	int total_freq = 0;
	for (const auto& word : term) {
		for (const auto& p : doc) {
			int tf = 0;
			double idf = 0;
			double tfidf = 0;
			int df = 0;
			auto it = map.find(word);
			if (it == map.end()) {
				continue;
			}
			df = it->second.size();
			int size = doc.size();
			if (size == 0 || df == 0) {
				continue;
			}
			vector<string> context = p.second;
			tf = CalTF(word,context);
			idf = CalIDF(df, size);
			total_freq += tf;
			tfidf = tf * idf;
			tf_idf[p.first] += tfidf;
		}
		if (unique.insert(word).second) {
			termfreq[word] = total_freq;
		}
	}
	vector<pair<string, double>> sorted_tfidf(tf_idf.begin(), tf_idf.end());
	sort(sorted_tfidf.begin(), sorted_tfidf.end(), [](const auto& a, const auto& b) { return a.second > b.second; });
	return sorted_tfidf;
}