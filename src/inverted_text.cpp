#include "inverted_text.h"
#include <string>
#include <vector>
#include <unordered_set>
#include <cstring>
#include <iostream>
#include <algorithm>
using namespace std;

Inverter::Inverter(const unordered_map<string, vector<int>>& map) {
	index = map;
}

unordered_map<string, vector<int>> Inverter::getMap() const {
	return index;
}

void Inverter::Searchmap(int doc_id, const vector<string>& text) {
	unordered_set<string> unique; // create a set to store text

	for (const auto& i : text) {
		if (unique.insert(i).second) { // insert the text into set and see whether the text has exist more than one time (the system only allow text record into map one time only)
			index[i].push_back(doc_id);
		}
	}
}

vector<pair<string, int>> Inverter::inlist(const string& text){
	vector<pair<string,int>> ranks;
	unordered_map<string, vector<int>> map = getMap();
	for (const auto& p : map) {
		int rec = 0;
		string key = p.first;;
		for (int i = 0; i < min(text.length(), key.length()); i++) {
			if (text[i] == key[i]) {
				rec += 1;
			}
		}
		if (rec == key.length()) {
			return { { key,rec } };
		}
		if ((ranks.empty() || rec >= ranks.back().second) && rec !=0) {
			ranks.push_back({ key,rec });
		}
		else {
			for (int j = 0; j < ranks.size(); j++) {
				if (rec < ranks[j].second && rec !=0) {
					ranks.insert(ranks.begin() + j, { key,rec }); 
					break;
				}
			}
		}
	}
	if (ranks.empty()) {
		return {};
	}
	else {
		return ranks;
	}
}

vector<pair<string, vector<int>>> Inverter::search(const vector<string>& text) {
	/*vector<pair<string, int>> result = inlist(text);
	vector<pair<string, vector<int>>> fresult;
	if (result.empty()) {
		return {};
	}
	else if (result.size() == 1 && result[0].first == text) {
		return { {result.back().first,index[text]} };
	}
	else {
		for (const auto& res : result) {
			fresult.push_back({res.first,index[res.first]});
		}
		return fresult;
	}*/
	vector<pair<string, vector<int>>> fresult;
	vector<pair<string, vector<int>>> corres;
	for (const auto& term : text) {
		vector<pair<string, int>> result = inlist(term);
		if (result.empty()) {
			continue;
		}
		else if (result.size() == 1 && result[0].first == term) {
			corres.push_back({result[0].first,index[result[0].first]});
		}
		for (const auto& res : result) {
			fresult.push_back({ res.first,index[res.first] });
		}
	}
	if (corres.size() == text.size()) {
		corres.insert(corres.begin() + 0, { "match", {0} });
		return corres;
	}
	else {
		return fresult;
	}
}
