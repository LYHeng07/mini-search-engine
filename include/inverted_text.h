#pragma once
#include<vector>
#include <string>
#include<unordered_map>

class Inverter {
private:
	std::unordered_map<std::string, std::vector<int>> index;
public:
	void Searchmap(int doc_id, const std::vector<std::string>& text);
	std::vector<int> search(const std::string& text);
};