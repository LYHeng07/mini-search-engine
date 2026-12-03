#include <iostream>
#include "tokenizer.h"
#include <string>
#include <vector>

using namespace std; 

int main() {
	Tokenizer tokenizer;
	vector<string> split = tokenizer.tokenize("Hello World, I love C++");

	for (string i : split) {
		cout << i << "\n";
	}
}