// currently use for testing

#include <iostream>
#include "filereader.h"
#include "inverted_text.h"
#include "document.h"
#include "tokenizer.h"
#include <string>
#include <vector>
#include <unordered_map>
#include "search_ranking.h"

using namespace std; 

int main() {
	Tokenizer tkn;
	Inverter inv;
	string enter_word;
	string word;
	rankalgo rnk;
	vector<pair<string, vector<int>>> getresult;
	unordered_map<int, string>  doc_id_name ;
	unordered_map<string, vector<string>>  doc_name_context;;
	vector<Document> document = Filereader::f_reader(R"(/test)");
	for (const Document& i : document) {
		vector<string> content = tkn.tokenize(i.getText());
		inv.Searchmap(i.getID(), content);
		doc_id_name[i.getID()] = i.getName();
		doc_name_context[i.getName()] = content;
	}
	int n;
	do {
		cout << "Enter a Word:" << endl;
		cin.ignore();
		string enter_word;
		getline(cin, enter_word);
		vector<string> word = tkn.tokenize(enter_word);
		getresult = inv.search(word);
		if (getresult.empty()) {
			cout << "Word Not Exist !!!";
		}
		else if (getresult[0].first == "match") {
			vector<pair<string, double>> result;
			unordered_map<string, vector<string>> docu;
			cout << "Successfully found !!\n";
			cout << "Result : \n";
			for (const auto& i : getresult) {
				if (i.first == "match") {
					continue;
				}
				for (const auto& j : i.second) {
					docu[doc_id_name[j]] = doc_name_context[doc_id_name[j]];
				}
				result = rnk.TF_IDF({ i.first }, docu, inv.getMap());
				cout << "Word : " << i.first << endl;
				for (const auto& res : result) {
					cout << "Document_name : " << res.first << endl;
				}
				cout << endl;
			}
		}
		else {
			cout << "Word Not Exist!!!\n";
			cout << "You may want to search :" << endl;
			for (const auto& i : getresult) {
				cout << "Word : " << i.first << endl;
				cout << " [";
				for (const auto& j : i.second) {
					cout << "Doc Name :" << doc_id_name[j] << " ";
				}
				cout << "]\n";
			}
		}
		cout << "\nEnter 1 to continue or other to quit";
		cin >> n;
	} while (n == 1);

	return 0;
}