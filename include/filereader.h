#pragma once

#include <vector>
#include <string>
#include "document.h"

class Filereader {
public:
	static std::vector<Document> f_reader(const std::string& path);
};