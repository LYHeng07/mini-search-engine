#pragma once

#include <vector>
#include <string>
#include <unordered_map>
#include <utility>
#include<unordered_set>

class rankalgo {
private:
	std::unordered_map<std::string, double> tf_idf;
	std::unordered_map<std::string, int> termfreq;
	std::unordered_set<std::string> unique;
public:
	std::unordered_map<std::string, int> getTF() const;
	int CalTF(const std::string& term, const std::vector<std::string>& context);
	double CalIDF(const int& df,const int& size);
	std::vector<std::pair<std::string,double>> TF_IDF(const std::vector<std::string>& term, const std::unordered_map<std::string, std::vector<std::string>>& doc,const std::unordered_map<std::string,std::vector<int>>& map);
};