// this file are using for split the text into word

#include "tokenizer.h"
#include <sstream>
#include <string>
#include <vector>
#include <cctype>

using namespace std;

vector<string> Tokenizer::tokenize(const string& text) {
	vector<string> words; // declare a list to store the words after split

	string word; // store the word after split

	stringstream ss(text); // split the text

	
	while (ss >> word) {
		string after; // store the word after filter

		// filter the word into word that only include letter,number and punctuation
		for (char i : word) {
			if (isalnum(i) || ispunct(i)) {
				after += tolower(i); 
			}
		}
		// push the word into list
		if (!after.empty()) {
			words.push_back(after);
		}
	}

	return words;

}