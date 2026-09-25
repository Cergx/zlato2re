#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace zlato2re {

struct TraceRecord {
    std::string type;
    std::string resource_id;
    std::uint64_t ordinal = 0;
    std::uint32_t kind = 0;
    std::int64_t key = 0;
    std::uint32_t phase = 0;
    std::string entry;
};

struct TraceDocument {
    std::string schema;
    std::vector<TraceRecord> records;
};

} // namespace zlato2re
