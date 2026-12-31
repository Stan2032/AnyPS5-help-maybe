#include "prx/libSceVideoOut/include/Output.hpp"
#include <chrono>
#include <cstdio>
#include <thread>
#ifndef FRAME_MS
#define FRAME_MS 20
#endif
int main() {
    const int handle = sceVideoOutOpen(255, 0, 0, nullptr);
    std::fprintf(stderr, "flip fixture: handle %d\n", handle);
    if (handle <= 0) return 4;
    auto next = std::chrono::steady_clock::now();
    for (long long frame = 0;; ++frame) {
        next += std::chrono::milliseconds(FRAME_MS);
        if (sceVideoOutSubmitFlip(handle, -1, 1, frame) != 0) return 5;
        while (sceVideoOutIsFlipPending(handle) != 0) std::this_thread::sleep_for(std::chrono::microseconds(200));
        std::this_thread::sleep_until(next);
    }
}
