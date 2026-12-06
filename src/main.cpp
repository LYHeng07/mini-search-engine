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
	string word;
	vector<int> doc_num;
	unordered_map<int, string> doc;
	vector<Document> document = Filereader::f_reader("test_docs");
	for (const Document& i : document) {
		vector<string> content = tkn.tokenize(i.getText());
		inv.Searchmap(i.getID(), content);
		doc[i.getID()] = i.getName();
	}
	int n;
	do {
		cout << "Enter a Word:" << endl;
		cin >> word;
		doc_num = inv.search(word);
		if (doc_num.empty()) {
			cout << "Not such word \n";
		}
		else {
			cout << "Result\n";
			for (const auto& i : doc_num) {
				cout << "doc " << i << " doc name : " << doc[i] << endl;
			}
		}
		cout << "Enter 1 to continue or other to quit";
		cin >> n;
	} while (n == 1);

	return 0;
}