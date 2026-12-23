#include <cassert>
#include <iostream>
#include "tfidf.hpp"

int main() {
    using namespace lecture_qa;
    assert((tokenize("Gradient, Descent! 42") ==
            std::vector<std::string>{"gradient", "descent", "42"}));

    TfidfIndex index;
    index.add_chunk("gradient descent minimizes the loss function");
    index.add_chunk("photosynthesis stores light energy in glucose");
    auto hits = index.search("what does gradient descent minimize");
    assert(!hits.empty() && hits[0].chunk_id == 0 && hits[0].score >= 0.08);

    // Refusal contract: unrelated query stays below min_score -> no hits.
    assert(index.search("quantum chromodynamics lattice gauge").empty());
    // Empty index / empty query never fabricate a hit.
    assert(TfidfIndex{}.search("anything").empty());
    assert(index.search("").empty());
    std::cout << "all tfidf tests passed\n";
    return 0;
}
