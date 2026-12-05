// currently use for testing

#include <iostream>
#include "filereader.h"
#include <string>
#include <vector>

using namespace std; 

int main() {
	vector<Document> content =  Filereader::f_reader("C:/Users/user/Downloads/test_docs/test_docs");
	for (const auto& i : content) {
		cout << i.getID() << " " << i.getName() << " " << i.getText() << endl;
	}

	return 0;
}