// currently use for testing

#include <iostream>
#include "filereader.h"
#include "inverted_text.h"
#include "document.h"
#include "tokenizer.h"
#include <string>
#include <vector>
#include <unordered_map>
#include <fstream>
#include <chrono>
#include "benchmark_rec.h"
#include "search_ranking.h"
#include <filesystem>

using namespace std; 
using namespace chrono;
namespace fs = filesystem;

int main() {
	fs::path dir = fs::current_path().parent_path();
	fs::path docs_path = dir / "data" / "docs";
	fs::path bm_path = dir / "data" / "benchmark";
	Record save;
	Tokenizer tkn;
	Inverter inv;
	string enter_word;
	string word;
	rankalgo rnk;
	Result getresult;
	unordered_map<int, string>  doc_id_name ;
	unordered_map<string, vector<string>>  doc_name_context;;
	vector<Document> document = Filereader::f_reader(docs_path.string());
	for (const Document& i : document) {
		vector<string> content = tkn.tokenize(i.getText());
		inv.Searchmap(i.getID(), content);
		doc_id_name[i.getID()] = i.getName();
		doc_name_context[i.getName()] = content;
	}
	int n;
	do {
		cout << "Enter a Word:" << endl;
		string enter_word;
		getline(cin, enter_word);
		auto start_time = high_resolution_clock::now();
		vector<string> word = tkn.tokenize(enter_word);
		getresult = inv.search(word);
		if (getresult.res.empty()) {
			cout << "Word Not Exist !!!";
		}
		else {
			if (getresult.is_exact_match) {
				cout << "Successfully found !!\n";
				cout << "Result : \n";
			}
			else {
				cout << "Word Not Exist!!!\n";
				cout << "You may want to search :" << endl;
			}
			vector<pair<string, double>> result;
			unordered_map<string, vector<string>> docu;
			for (int i = static_cast<int>(getresult.res.size()) - 1; i >= 0; i--) {
				docu.clear();
				for (const auto& j : getresult.res[i].second) {
					docu[doc_id_name[j]] = doc_name_context[doc_id_name[j]];
				}
				result = rnk.TF_IDF({ getresult.res[i].first }, docu, inv.getMap());
				cout << "Word : " << getresult.res[i].first << endl;
				for (const auto& res : result) {
					cout << "Document_name : " << res.first << endl;
				}
				cout << endl;
			}
		}
		auto end_time = high_resolution_clock::now();
		auto process_time = duration<double, milli>(end_time - start_time).count();
		string plot_time = save.plot_time(static_cast<int>(word.size()), process_time,bm_path.string());
		string plot_tf = save.plot_wordfreq(rnk.getTF(), bm_path.string());
		cout << plot_time << endl;
		cout << plot_tf << endl;
		cout << "\nEnter 1 to continue or other to quit";
		cin >> n;
		cin.ignore();
	} while (n == 1);

	return 0;
}