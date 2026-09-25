#include "trace_model.hpp"

#include <fstream>
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "usage: trace_validate <trace.jsonl>\n";
        return 2;
    }

    std::ifstream input(argv[1]);
    if (!input) {
        std::cerr << "cannot open trace: " << argv[1] << '\n';
        return 3;
    }

    std::string line;
    std::size_t lines = 0;
    while (std::getline(input, line)) {
        ++lines;
        if (line.find("\"schema\":\"zlato2re.trace.v1\"") == std::string::npos) {
            std::cerr << "invalid schema marker at line " << lines << '\n';
            return 4;
        }
    }

    std::cout << "trace schema markers: " << lines << '\n';
    std::cout << "full JSON field validation is intentionally delegated to the next recorder milestone\n";
    return 0;
}
