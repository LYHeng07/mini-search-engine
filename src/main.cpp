// currently use for testing

#include <iostream>
#include "filereader.h"
#include "inverted_text.h"
#include "document.h"
#include "tokenizer.h"
#include <string>
#include <vector>
#include <unordered_map>

using namespace std; 

int main() {
	Tokenizer tkn;
	Inverter inv;
	string enter_word;
	string word;
	vector<pair<string, vector<int>>> getresult;
	unordered_map<int, string> doc;
	vector<Document> document = Filereader::f_reader(R"(/test)");
	for (const Document& i : document) {
		vector<string> content = tkn.tokenize(i.getText());
		inv.Searchmap(i.getID(), content);
		doc[i.getID()] = i.getName();
	}
	int n;
	do {
		cout << "Enter a Word:" << endl;
		cin >> enter_word;
		for (int k = 0; k < enter_word.length(); k++) {
			word += tolower(enter_word[k]);
		}
		getresult = inv.search(word);
		if (getresult.empty()) {
			cout << "No such word in your file!! \n";
		}
		else if (getresult[0].first == word) {
			for (const auto& r : getresult[0].second) {
				cout << "Doc " << r << "\nDoc Name : " << doc[r] << endl;
			}
		}
		else {
			cout << "Not such Word\n\nYou may want to search:\n";
			for (int i = 0; i < getresult.size(); i++) {
				cout << "Word : " << getresult[i].first;
				cout << " Avalibale at Doc [ ";
				for (int j = 0; j < getresult[i].second.size(); j++) {
					cout << doc[getresult[i].second[j]] << " ";
				}
				cout << "]\n";
			}
		}
		cout << "\nEnter 1 to continue or other to quit";
		cin >> n;
	} while (n == 1);

	return 0;
}