#include "inverted_text.h"
#include <string>
#include <vector>
#include <unordered_set>
using namespace std;

void Inverter::Searchmap(int doc_id, const vector<string>& text) {
	unordered_set<string> unique; // create a set to store text

	for (const auto& i : text) {
		if (unique.insert(i).second) { // insert the text into set and see whether the text has exist more than one time (the system only allow text record into map one time only)
			index[i].push_back(doc_id);
		}
	}
}

vector<int> Inverter::search(const string& text) {
	if (index.find(text) == index.end()) {
		return {};
	}
	else {
		return index[text];
	}
}