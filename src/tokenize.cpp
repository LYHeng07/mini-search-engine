#include "tokenizer.h"
#include <sstream>
#include <string>
#include <vector>
#include <cctype>

using namespace std;

vector<string> Tokenizer::tokenize(const string& text) {
	vector<string> words;

	string word;

	stringstream ss(text);

	while (ss >> word) {
		string aftersplit;

		for (char i : word) {
			if (isalnum(i) || ispunct(i)) {
				aftersplit += i;
			}
		}

		if (!aftersplit.empty()) {
			words.push_back(aftersplit);
		}
	}

	return words;

}