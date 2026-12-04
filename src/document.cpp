#include "document.h"

#include <vector>
#include <string>

using namespace std;

// constructor : insert the value from user into private variables
Document::Document(int doc_id, string name, string text) {
	id = doc_id;
	doc_name = name;
	content = text;
}

// getter function: return the value of private variables
int Document::getID() const {
	return id;
}

string Document::getName() const {
	return doc_name;
}

string Document::getText() const {
	return content;
}