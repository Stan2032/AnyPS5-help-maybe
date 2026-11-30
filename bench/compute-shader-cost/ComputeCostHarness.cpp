#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "prx/libSceAgcDriver/Graphics/include/Draw.hpp"
#include "ControlFlow/GraphBuilder.hpp"
#include "RdnaDecoder/RdnaInstructionDecoder.hpp"
#include "Recompiler.hpp"
#include "PipelineSpecialization.hpp"
#include "VulkanTestDevice.hpp"
#include "prx/libc/include/GuestAllocations.hpp"
#include <sys/resource.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iterator>
#include <span>
#include <string>
#include <vector>

namespace {

using AgcDriver::Graphics::Require;
using ShaderRecompiler::ShaderStage;

std::uint32_t Lanes = 32;
constexpr std::uint32_t UserData = 14;
constexpr std::uint32_t TableOffset = 0x270;

alignas(4096) std::array<std::uint32_t, 64> Input{};
alignas(4096) std::array<std::uint32_t, 64> Output{};
alignas(4096) std::array<std::uint32_t, 64 * 4> Table{};
alignas(4096) std::array<std::uint32_t, 4096> Block{};

std::vector<std::uint32_t> Caller() {
    std::vector<std::uint32_t> code{Lanes == 64u ? 0x8f15860eu : 0x8f15850eu, 0x4a060015u, 0x34040682u, 0xe0301000u, 0x80000102u, 0xbf8c3f70u, 0xbeaa047eu, 0x7e600281u};
    const auto loop = static_cast<std::int32_t>(code.size());
    code.insert(code.end(), {0x7e280500u, 0xbea8047eu, 0x7da40014u, 0x7e600280u});
    code.insert(code.end(), {0x8f148414u, 0xf4080406u, 0xfa000270u, 0xbf8cc07fu, 0xf4280208u, 0x28000000u, 0xbf8cc07fu, 0xbe8e0308u, 0xbe8f0309u, 0xbe8e210eu});
    code.insert(code.end(), {0xbefe0428u, 0x7daa6080u});
    code.push_back(0xbf890000u | (static_cast<std::uint32_t>(loop - static_cast<std::int32_t>(code.size() + 1u)) & 0xffffu));
    code.insert(code.end(), {0xbefe042au, 0xe0701000u, 0x80010102u, 0xbf810000u});
    return code;
}

std::array<std::uint32_t, 4> BufferDescriptor(const void* data, std::uint32_t bytes) {
    const auto address = reinterpret_cast<std::uintptr_t>(data);
    return {static_cast<std::uint32_t>(address), static_cast<std::uint32_t>((address >> 32u) & 0xffffu), bytes, 0x31016facu};
}

std::vector<std::uint32_t> UserDataWords() {
    std::vector<std::uint32_t> words(UserData, 0u);
    const auto input = BufferDescriptor(Input.data(), Lanes * 4u);
    const auto output = BufferDescriptor(Output.data(), Lanes * 4u);
    std::copy(input.begin(), input.end(), words.begin());
    std::copy(output.begin(), output.end(), words.begin() + 4);
    const auto block = reinterpret_cast<std::uintptr_t>(Block.data());
    words[12] = static_cast<std::uint32_t>(block);
    words[13] = static_cast<std::uint32_t>(block >> 32u);
    return words;
}

std::vector<ShaderRecompiler::TableCallee> LoadCallees(const char* path) {
    std::ifstream file(path, std::ios::binary);
    std::vector<char> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    std::size_t at = 0;
    const auto take = [&](void* out, std::size_t size) {
        Require(at + size <= bytes.size(), "truncated callee file");
        std::memcpy(out, bytes.data() + at, size);
        at += size;
    };
    std::uint32_t count = 0;
    take(&count, 4);
    std::vector<ShaderRecompiler::TableCallee> callees(count);
    for (auto& callee : callees) {
        std::uint32_t words = 0;
        take(&callee.target, 8);
        take(&words, 4);
        callee.code.resize(words);
        take(callee.code.data(), words * 4u);
    }
    return callees;
}

double MaxRssMiB() {
    rusage usage{};
    getrusage(RUSAGE_SELF, &usage);
    return static_cast<double>(usage.ru_maxrss) / 1024.0;
}

double Since(std::chrono::steady_clock::time_point start) {
    return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
}

}

int main(int argc, char** argv) {
    try {
        Require(argc >= 4, "usage: callees.bin lanes hostWave [out.spv]");
        Lanes = static_cast<std::uint32_t>(std::atoi(argv[2]));
        const auto hostWave = static_cast<std::uint32_t>(std::atoi(argv[3]));
        const auto device = OpenVulkanTestDevice();
        if (!device) return VulkanTestSkipped;
        const auto target = device->ComputeTarget(hostWave);
        {
            GuestAllocations::Mutation mutation;
            mutation.Add(Block.data(), sizeof(Block), true, true, true);
            mutation.Add(Table.data(), sizeof(Table), true, true, true);
            mutation.Add(Input.data(), sizeof(Input), true, true, true);
            mutation.Add(Output.data(), sizeof(Output), true, true, true);
        }
        const auto callees = LoadCallees(argv[1]);
        std::size_t calleeWords = 0;
        for (const auto& callee : callees) calleeWords += callee.code.size();
        const auto caller = Caller();
        const auto program = ShaderRecompiler::RdnaInstructionDecoder{}.Decode(caller);
        const ShaderRecompiler::SwappcInfo swappc{false, 0u, UserData, Lanes};
        const auto calls = ShaderRecompiler::FindTableCalls(program, swappc);
        Require(calls.size() == 1u, "the caller holds " + std::to_string(calls.size()) + " table calls");
        const std::vector<std::vector<ShaderRecompiler::TableCallee>> tableCallees{callees};
        const auto linked = ShaderRecompiler::LinkCalls(program, {}, {}, calls, tableCallees);
        for (std::uint32_t index = 0; index < Lanes; ++index) Input[index] = 0x9e3779b9u * (index + 1u);
        for (std::uint32_t lane = 0; lane < Lanes; ++lane) {
            const auto calleeTarget = callees[lane % callees.size()].target;
            Table[lane * 4u] = static_cast<std::uint32_t>(calleeTarget);
            Table[lane * 4u + 1u] = static_cast<std::uint32_t>(calleeTarget >> 32u);
        }
        const auto table = BufferDescriptor(Table.data(), static_cast<std::uint32_t>(Table.size() * 4u));
        std::copy(table.begin(), table.end(), Block.begin() + TableOffset / 4u);
        for (std::size_t index = 0x1000 / 4; index < Block.size(); ++index) Block[index] = static_cast<std::uint32_t>(index * 0x01000193u);
        Output.fill(0xdeadbeefu);
        const auto userData = UserDataWords();
        constexpr std::uint64_t address = 0x700000u;
        const std::array<ShaderRecompiler::MemoryRegion, 3> memory{{
            {address, std::as_bytes(std::span(linked.code))},
            {reinterpret_cast<std::uintptr_t>(Block.data()), std::as_bytes(std::span(Block))},
            {reinterpret_cast<std::uintptr_t>(Table.data()), std::as_bytes(std::span(Table))},
        }};
        ShaderRecompiler::ShaderComputeStageInfo compute{{Lanes, 1, 1}, 0u, {true, false, false}, false, 1};
        ShaderRecompiler::RecompileRequest request{
            {ShaderStage::Compute, address, linked.code, 0, {}},
            {Lanes, 0, userData, compute, std::nullopt, std::nullopt, memory},
            target,
            {0, 0, 0, 128u}
        };
        request.context.linkedCallFallbacks = linked.fallbacks;
        request.useCache = false;
        const auto rssBefore = MaxRssMiB();
        const auto recompileStart = std::chrono::steady_clock::now();
        auto result = ShaderRecompiler::Recompile(request);
        const auto recompileMs = Since(recompileStart);
        const auto rssRecompiled = MaxRssMiB();
        if (argc >= 5) {
            std::ofstream out(argv[4], std::ios::binary);
            out.write(reinterpret_cast<const char*>(result.spirv.data()), static_cast<std::streamsize>(result.spirv.size() * 4u));
        }
        if (const char* in = std::getenv("BENCH_SPIRV_IN")) {
            std::ifstream file(in, std::ios::binary);
            std::vector<char> bytes((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
            std::vector<std::uint32_t> words(bytes.size() / 4u);
            std::memcpy(words.data(), bytes.data(), words.size() * 4u);
            Require(words.size() > 5u && words[0] == 0x07230203u, "BENCH_SPIRV_IN is not SPIR-V");
            result.spirv = std::move(words);
        }
        if (std::getenv("BENCH_SPIRV_ONLY") != nullptr) {
            std::printf("RESULT callees=%zu spirv_words=%zu recompile_ms=%.1f\n", callees.size(), result.spirv.size(), recompileMs);
            return 0;
        }
        const auto pipelineStart = std::chrono::steady_clock::now();
        device->PrebuildComputePipeline(result, address);
        const auto pipelineMs = Since(pipelineStart);
        if (std::getenv("BENCH_PIPELINE_ONLY") != nullptr) {
            std::printf("RESULT callees=%zu spirv_words=%zu pipeline_ms=%.1f rss_pipeline_mib=%.1f built=%d\n", callees.size(), result.spirv.size(), pipelineMs, MaxRssMiB(), device->HasComputePipeline(result) ? 1 : 0);
            return 0;
        }
        const auto rssPipeline = MaxRssMiB();
        Require(device->HasComputePipeline(result), "the pipeline was not built");
        double pagedMs = -1.0;
        double rssPaged = -1.0;
        if (std::getenv("BENCH_PAGED") != nullptr) {
            auto paged = result;
            bool found = false;
            for (auto& constant : paged.specialization) {
                if (constant.id == ShaderRecompiler::PipelineSpecialization::StorePages) {
                    constant.value = 1u;
                    found = true;
                }
            }
            Require(found, "the module has no store-pages specialization");
            const auto pagedStart = std::chrono::steady_clock::now();
            device->PrebuildComputePipeline(paged, address + 0x100000u);
            pagedMs = Since(pagedStart);
            rssPaged = MaxRssMiB();
            Require(device->HasComputePipeline(paged), "the store-pages pipeline was not built");
        }
        const auto dispatchStart = std::chrono::steady_clock::now();
        device->Dispatch(result, 1, 1, 1, {}, address);
        device->WaitIdle();
        const auto dispatchMs = Since(dispatchStart);
        const auto rssDispatch = MaxRssMiB();
        {
            std::uint32_t outHash = 2166136261u;
            std::uint32_t blockHash = 2166136261u;
            for (const auto word : Output) outHash = (outHash ^ word) * 16777619u;
            for (const auto word : Block) blockHash = (blockHash ^ word) * 16777619u;
            std::printf("CHECK out=%08x block=%08x out0=%08x out31=%08x\n", outHash, blockHash, Output[0], Output[31]);
        }
        Output.fill(0xdeadbeefu);
        const auto secondStart = std::chrono::steady_clock::now();
        device->Dispatch(result, 1, 1, 1, {}, address);
        device->WaitIdle();
        const auto secondMs = Since(secondStart);
        std::uint32_t written = 0;
        for (std::uint32_t lane = 0; lane < Lanes; ++lane) written += Output[lane] != 0xdeadbeefu ? 1u : 0u;
        std::printf("RESULT callees=%zu callee_words=%zu linked_words=%zu spirv_words=%zu recompile_ms=%.1f pipeline_ms=%.1f paged_pipeline_ms=%.1f rss_paged_mib=%.1f dispatch_ms=%.1f second_dispatch_ms=%.1f rss_dispatch_mib=%.1f rss_start_mib=%.1f rss_recompiled_mib=%.1f rss_pipeline_mib=%.1f lanes_written=%u/%u\n",
            callees.size(), calleeWords, linked.code.size(), result.spirv.size(), recompileMs, pipelineMs, pagedMs, rssPaged, dispatchMs, secondMs, rssDispatch, rssBefore, rssRecompiled, rssPipeline, written, Lanes);
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
