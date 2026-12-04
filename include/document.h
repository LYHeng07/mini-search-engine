#pragma once

#include <vector>
#include <string>

class Document {
private:
	int id;
	std::string doc_name;
	std::string content;
public:
	Document(int id, std::string name, std::string text); // define constructor function

	// define getter function
	int getID() const;
	std::string getName() const; 
	std::string getText() const;
};