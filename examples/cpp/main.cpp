// Demo CLI: synthetic chunks, or: tfidf_retrieval "question" chunk1.txt [...]
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include "tfidf.hpp"

int main(int argc, char** argv) {
    lecture_qa::TfidfIndex index;
    std::string query = "What does gradient descent minimize?";
    if (argc >= 3) {
        query = argv[1];
        for (int i = 2; i < argc; ++i) {
            std::ifstream in(argv[i]);
            if (!in) { std::cerr << "cannot open " << argv[i] << '\n'; return 1; }
            std::ostringstream ss; ss << in.rdbuf();
            index.add_chunk(ss.str());
        }
    } else {
        index.add_chunk("Gradient descent minimizes a loss function by stepping "
                        "opposite to the gradient of the loss.");
        index.add_chunk("Photosynthesis converts light energy into chemical "
                        "energy stored in glucose.");
        index.add_chunk("A hash table stores key value pairs with average "
                        "constant time lookup.");
    }
    auto hits = index.search(query);  // default min_score = 0.08, as in the Python core
    if (hits.empty()) {
        std::cout << "Refused: no chunk reached the min_score threshold.\n";
        return 0;
    }
    for (const auto& h : hits) {
        std::cout << "[chunk " << h.chunk_id << " score "
                  << std::fixed << std::setprecision(3) << h.score << "] "
                  << h.text << '\n';
    }
    return 0;
}
