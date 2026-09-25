#include "trace_recorder.hpp"

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    zlato2re::TraceRecorder recorder(argv[1]);
    recorder.writeMetadata({"smoke", "fixture", "hash", 1, 2, 640, 480, "closed", 3});
    recorder.writeRegistration(1, "door", 4, 0x1234, 1792, R"({"14":4,"6cc":1234})");
    recorder.writeCompare(1, 2, 4, 2, 1234, 987, 1, "0x1202bbdc");
    recorder.writeDispatch(7, 1, 4, "0x1202e410", R"(["0x1"])", R"({"6cc":1234})");
    recorder.writeObjectWindow(1, 0x1234, 0, "00ff", R"({"14":4})");
    recorder.writeBlit(1, "door", "0x1202e410", "0x1202c6f0", 4, {0, 0, 24, 18}, {1, 2, 24, 18}, 0);
}
