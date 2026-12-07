#include "inverted_text.h"
#include <string>
#include <vector>
#include <unordered_set>
#include <cstring>
using namespace std;

void Inverter::Searchmap(int doc_id, const vector<string>& text) {
	unordered_set<string> unique; // create a set to store text

	for (const auto& i : text) {
		if (unique.insert(i).second) { // insert the text into set and see whether the text has exist more than one time (the system only allow text record into map one time only)
			index[i].push_back(doc_id);
		}
	}
}

Inverter::Inverter(const std::unordered_map<std::string, std::vector<int>>& map) {
	index = map;
}

unordered_map<string, vector<int>> Inverter::getMap() const {
	return index;
}

vector<int> inlist(const string& text){
	Inverter inv;
	int record = 0;
	vector<pair<string,int>> ranks;
	unordered_map<string, vector<int>> map = inv.getMap();
	for (const auto& p : map) {
		int rec = 0;
		string key = p.first;
		for (int i = 0; i < key.length(); i++) {
			if (text[i] == key[i]) {
				rec += 1;
				record += 1;
			}
		}
		if (ranks.empty()) {
			ranks.push_back({ key,rec });
		}
		else {
			for (const auto& j : ranks) {
				if (record < j.second) {
					ranks.insert(ranks.begin() + i, { key,rec }); // find the index of j
					// to be continue
				}
			}
		}
	}
	if (record == 0) {
		return {};
	}
	else {
		
	}
}


vector<int> Inverter::search(const string& text) {
	/*
	if (index.find(text) == index.end()) {
		return {};
	}
	else {
		return index[text];
	}
	*/
	
}