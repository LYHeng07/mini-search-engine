#pragma once
#include<vector>
#include <string>
#include<unordered_map>

struct Result{
	std::vector<std::pair<std::string, std::vector<int>>> res;
	bool is_exact_match = false;
};

class Inverter {
private:
	std::unordered_map<std::string, std::vector<int>> index;
public:
	Inverter() = default;
	Inverter(const std::unordered_map<std::string, std::vector<int>>& map);
	std::unordered_map<std::string, std::vector<int>> getMap() const;
	void Searchmap(int doc_id, const std::vector<std::string>& text);
	std::vector<std::pair<std::string, int>> inlist(const std::string& text);
	Result search(const std::vector<std::string>& text);
};