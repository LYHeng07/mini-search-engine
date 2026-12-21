#pragma once
#include <string>
#include <unordered_map>

class Record {
public:
	std::string plot_time(const int& word_size, const double& process_time, const std::string& path);
	std::string plot_wordfreq(std::unordered_map<std::string,int> termfreq, const std::string& path);
};
