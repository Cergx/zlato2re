#include "trace_recorder.hpp"

#include <sstream>
#include <stdexcept>

namespace zlato2re {
namespace {

std::string json(const std::string& value) {
    std::ostringstream out;
    out << '"';
    for (const char ch : value) {
        if (ch == '\\' || ch == '"') out << '\\';
        out << ch;
    }
    out << '"';
    return out.str();
}

std::string hex(std::uintptr_t value) {
    std::ostringstream out;
    out << "0x" << std::hex << value;
    return out.str();
}

std::string rect(const RecorderRect& value) {
    return "{\"x\":" + std::to_string(value.x) + ",\"y\":" + std::to_string(value.y)
         + ",\"w\":" + std::to_string(value.width) + ",\"h\":"
         + std::to_string(value.height) + "}";
}

} // namespace

TraceRecorder::TraceRecorder(const std::string& path) : output_(path, std::ios::out | std::ios::trunc) {
    if (!output_) throw std::runtime_error("cannot open trace output: " + path);
}

TraceRecorder::~TraceRecorder() = default;

void TraceRecorder::line(const std::string& value) {
    output_ << value << '\n';
    output_.flush();
    if (!output_) throw std::runtime_error("trace write failed");
}

void TraceRecorder::writeMetadata(const RecorderMetadata& metadata) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"metadata\",\"run\":"
         + json(metadata.run) + ",\"fixture\":" + json(metadata.fixture)
         + ",\"binary_sha256\":" + json(metadata.binary_sha256)
         + ",\"camera\":{\"x\":" + std::to_string(metadata.camera_x)
         + ",\"y\":" + std::to_string(metadata.camera_y) + "},\"viewport\":{\"width\":"
         + std::to_string(metadata.viewport_width) + ",\"height\":"
         + std::to_string(metadata.viewport_height) + "},\"door_state\":"
         + json(metadata.door_state) + ",\"frame\":" + std::to_string(metadata.frame) + "}");
}

void TraceRecorder::writeRegistration(std::uint64_t ordinal, const std::string& resourceId,
                                      std::uint32_t kind, std::uintptr_t rawPointer,
                                      std::uint32_t objectSize, const std::string& snapshotJson) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"registration\",\"ordinal\":"
         + std::to_string(ordinal) + ",\"resource_id\":" + json(resourceId)
         + ",\"kind\":" + std::to_string(kind) + ",\"raw_pointer\":" + json(hex(rawPointer))
         + ",\"object_size\":" + std::to_string(objectSize) + ",\"snapshot\":"
         + snapshotJson + "}");
}

void TraceRecorder::writeCompare(std::uint64_t leftOrdinal, std::uint64_t rightOrdinal,
                                 std::uint32_t leftKind, std::uint32_t rightKind,
                                 std::int64_t leftKey, std::int64_t rightKey,
                                 std::int32_t result, const char* source) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"compare\",\"left_ordinal\":"
         + std::to_string(leftOrdinal) + ",\"right_ordinal\":" + std::to_string(rightOrdinal)
         + ",\"left_kind\":" + std::to_string(leftKind) + ",\"right_kind\":"
         + std::to_string(rightKind) + ",\"left_key\":" + std::to_string(leftKey)
         + ",\"right_key\":" + std::to_string(rightKey) + ",\"result\":"
         + std::to_string(result) + ",\"source\":" + json(source) + "}");
}

void TraceRecorder::writeDispatch(std::uint32_t phase, std::uint64_t ordinal,
                                  std::uint32_t kind, const char* entry,
                                  const std::string& argsJson, const std::string& snapshotJson) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"dispatch\",\"phase\":"
         + std::to_string(phase) + ",\"ordinal\":" + std::to_string(ordinal)
         + ",\"kind\":" + std::to_string(kind) + ",\"entry\":" + json(entry)
         + ",\"args\":" + argsJson + ",\"snapshot\":" + snapshotJson + "}");
}

void TraceRecorder::writeBlit(std::uint64_t ordinal, const std::string& resourceId,
                              const char* caller, const char* entry, std::uint32_t mode,
                              const RecorderRect& sourceRect, const RecorderRect& destRect,
                              std::uint32_t flags) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"blit\",\"caller\":"
         + json(caller) + ",\"entry\":" + json(entry) + ",\"mode\":"
         + std::to_string(mode) + ",\"ordinal\":" + std::to_string(ordinal)
         + ",\"resource_id\":" + json(resourceId) + ",\"source_rect\":"
         + rect(sourceRect) + ",\"dest_rect\":" + rect(destRect)
         + ",\"flags\":" + std::to_string(flags) + "}");
}

void TraceRecorder::writeObjectWindow(std::uint64_t ordinal, std::uintptr_t base,
                                      std::uint32_t offset, const std::string& bytes,
                                      const std::string& fieldsJson) {
    line("{\"schema\":\"zlato2re.trace.v1\",\"type\":\"object_window\",\"ordinal\":"
         + std::to_string(ordinal) + ",\"base\":" + json(hex(base))
         + ",\"offset\":" + std::to_string(offset) + ",\"bytes\":" + json(bytes)
         + ",\"fields\":" + fieldsJson + "}");
}

} // namespace zlato2re
