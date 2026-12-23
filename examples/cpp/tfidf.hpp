// Header-only TF-IDF cosine retrieval (C++17, standard library only).
// Mirrors the Python core's contract: ranked chunks carry ids + scores,
// and callers refuse to answer below a min_score instead of guessing.
#pragma once
#include <algorithm>
#include <cmath>
#include <cctype>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace lecture_qa {

inline std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::string cur;
    for (unsigned char ch : text) {
        if (std::isalnum(ch)) {
            cur += static_cast<char>(std::tolower(ch));
        } else if (!cur.empty()) {
            tokens.push_back(cur);
            cur.clear();
        }
    }
    if (!cur.empty()) tokens.push_back(cur);
    return tokens;
}

struct Hit {
    std::size_t chunk_id;
    double score;
    std::string text;
};

class TfidfIndex {
  public:
    void add_chunk(std::string text) { chunks_.push_back(std::move(text)); }
    std::size_t size() const { return chunks_.size(); }

    // Ranked hits with score >= min_score, best first (ties: lower id first).
    std::vector<Hit> search(const std::string& query, double min_score = 0.08,
                            std::size_t top_k = 3) const {
        const std::size_t n = chunks_.size();
        if (n == 0) return {};
        std::vector<std::map<std::string, double>> docs(n);
        std::map<std::string, std::size_t> df;
        for (std::size_t i = 0; i < n; ++i) {
            auto toks = tokenize(chunks_[i]);
            for (const auto& t : toks) docs[i][t] += 1.0;
            for (auto& [t, c] : docs[i]) { c /= static_cast<double>(toks.size()); ++df[t]; }
        }
        auto idf = [&](const std::string& t) {
            auto it = df.find(t);
            double d = it == df.end() ? 0.0 : static_cast<double>(it->second);
            return std::log((1.0 + static_cast<double>(n)) / (1.0 + d)) + 1.0;
        };
        std::map<std::string, double> q;
        auto qtoks = tokenize(query);
        if (qtoks.empty()) return {};
        for (const auto& t : qtoks) q[t] += 1.0;
        double qnorm = 0.0;
        for (auto& [t, c] : q) { c = c / static_cast<double>(qtoks.size()) * idf(t); qnorm += c * c; }
        qnorm = std::sqrt(qnorm);
        if (qnorm == 0.0) return {};

        std::vector<Hit> hits;
        for (std::size_t i = 0; i < n; ++i) {
            double dot = 0.0, dnorm = 0.0;
            for (auto& [t, tf] : docs[i]) {
                double w = tf * idf(t);
                dnorm += w * w;
                auto it = q.find(t);
                if (it != q.end()) dot += w * it->second;
            }
            double score = dnorm == 0.0 ? 0.0 : dot / (std::sqrt(dnorm) * qnorm);
            if (score >= min_score) hits.push_back({i, score, chunks_[i]});
        }
        std::sort(hits.begin(), hits.end(), [](const Hit& a, const Hit& b) {
            return a.score != b.score ? a.score > b.score : a.chunk_id < b.chunk_id;
        });
        if (hits.size() > top_k) hits.resize(top_k);
        return hits;
    }

  private:
    std::vector<std::string> chunks_;
};

}  // namespace lecture_qa
