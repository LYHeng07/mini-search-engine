// currently use for testing

#include <iostream>
#include "document.h"
#include <string>
#include <vector>

using namespace std; 

int main() {
	Document doc1(0001, "doc1.txt", "Ilovve c++");
	cout << doc1.getID() << doc1.getName() << doc1.getText();
}