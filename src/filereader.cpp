#include "filereader.h"
#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <filesystem>

using namespace std;
namespace fs = filesystem;

vector<Document> Filereader::f_reader(const string& path) {
	vector<Document> documents; // create Document type vector
	int doc_id = 1;
	for (const auto& file : fs::directory_iterator(path)) { // loop in all the file inside the folder
		if (file.is_regular_file() && file.path().extension() == ".txt") { // check whether the file is regular file and txt file
			ifstream f(file.path()); //allow input from file
			if (!f.is_open()) {
				cerr << "Error！ file can't open !" << endl;
			}
			else {
				string content;
				string line;
				while (getline(f, line)) { //input from file
					content += line + " ";
				}
				documents.push_back(Document(doc_id, file.path().filename().string(), content)); // or emplace_back() (allow push_back by automatically create an object)
				doc_id++;
				f.close();
			}
		}
	}
	return documents;
}


