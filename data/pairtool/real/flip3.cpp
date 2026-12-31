#include "SceTypes.hpp"
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <thread>
#include <filesystem>
#include <fstream>
#ifndef FRAME_MS
#define FRAME_MS 20
#endif
int Open(int user, int bus, int index, const void* parameter) asm("Up36PTk687E");
int SubmitFlip(int handle, int index, int mode, std::int64_t argument) asm("U46NwOiJpys");
int IsFlipPending(int handle) asm("zgXifHT9ErY");
int RegisterBuffers2(int handle, int set, int start, const VideoOutBuffers* buffers, int count, const VideoOutBufferAttribute2* attribute, int category, void* option) asm("rKBUtgRrtbk");
void SetBufferAttribute2(VideoOutBufferAttribute2* attribute, std::uint64_t format, std::uint32_t tiling, std::uint32_t width, std::uint32_t height, std::uint64_t option, std::uint32_t dcc, std::uint64_t clear) asm("PjS5uASwcV8");
int main() {
#ifdef TROUBLE
    {
        int runs = 0;
        std::ifstream(TROUBLE) >> runs;
        std::ofstream(TROUBLE) << ++runs;
        std::ofstream log(TROUBLE ".log", std::ios::app);
        log << "run " << runs;
        for (const char* root : {"_sd", "_sd_mem"}) {
            const auto file = std::filesystem::path(root) / "slot" / "data.txt";
            std::string text = "missing";
            std::ifstream(file) >> text;
            log << ' ' << root << '=' << text;
            if (std::filesystem::exists(file)) std::ofstream(file) << "changed_by_the_title";
        }
        log << std::endl;
        if (runs == CRASH_AT) std::abort();
    }
#endif
    constexpr std::uint32_t width = 640, height = 360;
    const int handle = Open(255, 0, 0, nullptr);
    std::fprintf(stderr, "flip fixture: handle %d, %d ms\n", handle, FRAME_MS);
    if (handle <= 0) return 4;
    VideoOutBuffers buffers[2]{};
    for (int index = 0; index < 2; ++index) {
        buffers[index].data = std::aligned_alloc(65536, 65536 * 16);
        std::memset(const_cast<void*>(static_cast<const void*>(buffers[index].data)), index ? 0x30 : 0x60, 65536 * 16);
    }
    VideoOutBufferAttribute2 attribute{};
    SetBufferAttribute2(&attribute, 0x8000000000000000ull, 1, width, height, 0, 0, 0);
    if (RegisterBuffers2(handle, 0, 0, buffers, 2, &attribute, 0, nullptr) != 0) return 6;
    auto next = std::chrono::steady_clock::now();
    for (std::int64_t frame = 0;; ++frame) {
        next += std::chrono::milliseconds(FRAME_MS);
        if (SubmitFlip(handle, static_cast<int>(frame & 1), 1, frame) != 0) return 5;
        while (IsFlipPending(handle) != 0) std::this_thread::sleep_for(std::chrono::microseconds(200));
        std::this_thread::sleep_until(next);
    }
}
