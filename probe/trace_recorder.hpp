#pragma once

#include <cstdint>
#include <fstream>
#include <string>

namespace zlato2re {

struct RecorderMetadata {
    std::string run;
    std::string fixture;
    std::string binary_sha256;
    std::int32_t camera_x = 0;
    std::int32_t camera_y = 0;
    std::int32_t viewport_width = 0;
    std::int32_t viewport_height = 0;
    std::string door_state;
    std::uint64_t frame = 0;
};

struct RecorderRect {
    std::int32_t x = 0;
    std::int32_t y = 0;
    std::int32_t width = 0;
    std::int32_t height = 0;
};

class TraceRecorder final {
public:
    explicit TraceRecorder(const std::string& path);
    ~TraceRecorder();

    TraceRecorder(const TraceRecorder&) = delete;
    TraceRecorder& operator=(const TraceRecorder&) = delete;

    void writeMetadata(const RecorderMetadata& metadata);
    void writeRegistration(std::uint64_t ordinal, const std::string& resourceId,
                           std::uint32_t kind, std::uintptr_t rawPointer,
                           std::uint32_t objectSize,
                           const std::string& snapshotJson = "{}");
    void writeCompare(std::uint64_t leftOrdinal, std::uint64_t rightOrdinal,
                      std::uint32_t leftKind, std::uint32_t rightKind,
                      std::int64_t leftKey, std::int64_t rightKey,
                      std::int32_t result, const char* source);
    void writeDispatch(std::uint32_t phase, std::uint64_t ordinal,
                       std::uint32_t kind, const char* entry,
                       const std::string& argsJson = "[]",
                       const std::string& snapshotJson = "{}");
    void writeBlit(std::uint64_t ordinal, const std::string& resourceId,
                   const char* caller, const char* entry, std::uint32_t mode,
                   const RecorderRect& sourceRect, const RecorderRect& destRect,
                   std::uint32_t flags);
    void writeObjectWindow(std::uint64_t ordinal, std::uintptr_t base,
                           std::uint32_t offset, const std::string& bytes,
                           const std::string& fieldsJson = "{}");

private:
    void line(const std::string& value);
    std::ofstream output_;
};

} // namespace zlato2re
