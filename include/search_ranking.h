#pragma once

#include <vector>
#include <string>
#include <unordered_map>
#include <utility>

class rankalgo {
private:
	std::unordered_map<std::string, double> tf_idf;
public:
	int CalTF(const std::string& term, const std::vector<std::string>& context);
	double CalIDF(const int& df,const int& size);
	std::vector<std::pair<std::string,double>> TF_IDF(const std::vector<std::string>& term, const std::unordered_map<std::string, std::vector<std::string>>& doc,const std::unordered_map<std::string,std::vector<int>>& map);
};